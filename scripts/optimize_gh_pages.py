#!/usr/bin/env python3
"""
optimize_gh_pages.py
Optimizes a static GitHub Pages site (index.html + pages/*.html + assets/images/*):
  1. Converts PNG/JPG/JPEG images in assets/images/ to resized WebP siblings
     (keeping originals intact for OpenGraph / Twitter social meta tags).
  2. Generates tiny (~250-byte) 24px blurred Base64 WebP placeholders (LQIP).
  3. Rewrites <img> tags across HTML files with WebP src, width/height attributes,
     inline Base64 blur-up background, loading="lazy" (eager + high priority for hero),
     and decoding="async" — while protecting <script>, <pre>, and <code> blocks.
  4. Removes cache-defeating <meta http-equiv="Cache-Control" ...> tags, adds
     loading="lazy" to all <iframe> embeds, defers heavy <head> CDN scripts,
     and optionally converts eager <object> PDF embeds into click-to-load previews.
"""

import argparse
import base64
import io
import os
import re
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

# ── Configuration ────────────────────────────────────────────────────────────
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
HEAVY_HEAD_LIBS = (
    "three.min.js",
    "OrbitControls.js",
    "d3.v7.min.js",
    "plotly-",
    "highlight.min.js",
)

LQIP_STYLE_ID = "gh-pages-lqip-style"
LQIP_HEAD_SNIPPET = f"""<style id="{LQIP_STYLE_ID}">
    img[width][height] {{ height: auto; }}
    img.lqip-img {{
        background-repeat: no-repeat;
        background-size: cover;
        background-position: center;
    }}
    img.lqip-loaded {{
        background-image: none !important;
    }}
</style>
<script id="gh-pages-lqip-script">
(function() {{
    function markLoaded(img) {{
        if (img && img.tagName === 'IMG') img.classList.add('lqip-loaded');
    }}
    document.addEventListener('load', function(e) {{ markLoaded(e.target); }}, true);
    document.addEventListener('DOMContentLoaded', function() {{
        document.querySelectorAll('img.lqip-img').forEach(function(img) {{
            if (img.complete && img.naturalWidth > 0) markLoaded(img);
        }});
    }});
}})();
</script>"""

# Quoted-attribute-safe tag matchers (immune to '>' inside attribute strings)
IMG_TAG_RE = re.compile(r'<img\b(?:[^>"\']|"[^"]*"|\'[^\']*\')*>', re.IGNORECASE | re.DOTALL)
IFRAME_TAG_RE = re.compile(r'<iframe\b(?:[^>"\']|"[^"]*"|\'[^\']*\')*>', re.IGNORECASE | re.DOTALL)
META_NOCACHE_RE = re.compile(
    r'\s*<meta\b[^>]*http-equiv\s*=\s*["\']Cache-Control["\'][^>]*>\s*',
    re.IGNORECASE,
)
PROTECTED_BLOCKS_RE = re.compile(
    r"(<script\b[^>]*>.*?</script>|<pre\b[^>]*>.*?</pre>|<code\b[^>]*>.*?</code>|<!--.*?-->)",
    re.IGNORECASE | re.DOTALL,
)
OBJECT_PDF_RE = re.compile(
    r'<object\b[^>]*data=["\']([^"\']+\.pdf)(#[^"\']*)?["\'][^>]*>.*?</object>',
    re.IGNORECASE | re.DOTALL,
)


def has_transparency(img: Image.Image) -> bool:
    if img.info.get("transparency", None) is not None:
        return True
    if img.mode == "P":
        transparent = img.info.get("transparency", -1)
        for _, index in img.getcolors():
            if index == transparent:
                return True
    elif img.mode in ("RGBA", "LA") or (img.mode == "PA"):
        alpha = img.getchannel("A")
        if alpha.getextrema()[0] < 250:
            return True
    return False


def make_lqip_base64(img: Image.Image, lqip_width: int = 24) -> str:
    """Builds a ~200-400 byte blurred WebP Base64 data URI."""
    w, h = img.size
    target_h = max(1, round(h * (lqip_width / max(1, w))))
    thumb = img.convert("RGB").resize((lqip_width, target_h), Image.Resampling.BILINEAR)
    thumb = thumb.filter(ImageFilter.GaussianBlur(radius=0.8))
    buf = io.BytesIO()
    thumb.save(buf, format="WEBP", quality=28, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/webp;base64,{b64}"


def optimize_images(
    images_dir: Path,
    max_width: int,
    logo_width: int,
    quality: int,
    dry_run: bool,
) -> dict[Path, dict]:
    """
    Converts images in assets/images/ to WebP and returns a metadata dictionary
    keyed by resolved file path (for both the original file and the .webp file).
    """
    catalog: dict[Path, dict] = {}
    if not images_dir.exists():
        print(f"[WARN] Images directory not found: {images_dir}")
        return catalog

    orig_total = 0
    webp_total = 0

    files = sorted(
        p for p in images_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )

    # Process non-webp sources first so generated .webp files don't get double-processed
    sources = [p for p in files if p.suffix.lower() != ".webp"]
    standalone_webps = [
        p for p in files
        if p.suffix.lower() == ".webp"
        and not any(p.with_suffix(ext).exists() for ext in (".png", ".jpg", ".jpeg", ".PNG", ".JPG", ".JPEG"))
    ]

    for src_path in sources + standalone_webps:
        try:
            with Image.open(src_path) as raw_im:
                im = ImageOps.exif_transpose(raw_im)
                is_logo = src_path.name.lower().startswith("logo-")
                limit_w = logo_width if is_logo else max_width

                alpha = has_transparency(im)
                im = im.convert("RGBA" if alpha else "RGB")

                w, h = im.size
                if w > limit_w:
                    new_h = max(1, round(h * (limit_w / w)))
                    im = im.resize((limit_w, new_h), Image.Resampling.LANCZOS)
                    w, h = im.size

                webp_path = src_path.with_suffix(".webp")
                buf = io.BytesIO()
                im.save(buf, format="WEBP", quality=quality, method=6)
                webp_bytes = buf.getvalue()

                orig_size = src_path.stat().st_size
                new_size = len(webp_bytes)

                # Only write WebP if it saves bytes or src isn't already WebP
                if src_path.suffix.lower() != ".webp" or new_size < orig_size:
                    if not dry_run:
                        webp_path.write_bytes(webp_bytes)
                    chosen_path = webp_path
                    chosen_size = new_size
                else:
                    chosen_path = src_path
                    chosen_size = orig_size

                orig_total += orig_size
                webp_total += chosen_size

                # Skip LQIP background on transparent images or tiny logos (<12 KB)
                lqip = None if (alpha or chosen_size < 12_000) else make_lqip_base64(im)

                meta = {
                    "webp_path": chosen_path.resolve(),
                    "width": w,
                    "height": h,
                    "lqip": lqip,
                    "alpha": alpha,
                }
                catalog[src_path.resolve()] = meta
                catalog[chosen_path.resolve()] = meta

                saving_pct = (1 - chosen_size / max(1, orig_size)) * 100
                print(
                    f"  [IMG] {src_path.name:<36} "
                    f"{orig_size/1024:>7.1f} KB -> {chosen_size/1024:>6.1f} KB "
                    f"(-{saving_pct:>4.1f}%) [{w}x{h}]"
                )
        except Exception as exc:
            print(f"  [ERR] Failed on {src_path.name}: {exc}")

    if orig_total > 0:
        print(
            f"\n  ==> Total Image Payload: {orig_total/1048576:.2f} MB -> "
            f"{webp_total/1048576:.2f} MB "
            f"(Saved {(orig_total - webp_total)/1048576:.2f} MB / "
            f"{(1 - webp_total/orig_total)*100:.1f}%)\n"
        )
    return catalog


def get_attr(tag: str, name: str) -> str | None:
    m = re.search(rf'\b{re.escape(name)}\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', tag, re.IGNORECASE | re.DOTALL)
    if not m:
        return None
    return m.group(1) if m.group(1) is not None else m.group(2)


def set_attr(tag: str, name: str, value: str) -> str:
    pattern = re.compile(rf'\b{re.escape(name)}\s*=\s*(?:"[^"]*"|\'[^\']*\')', re.IGNORECASE | re.DOTALL)
    replacement = f'{name}="{value}"'
    if pattern.search(tag):
        return pattern.sub(lambda _: replacement, tag, count=1)
    close = "/>" if tag.rstrip().endswith("/>") else ">"
    idx = tag.rfind(close)
    return f"{tag[:idx]} {replacement}{tag[idx:]}"


def clean_lqip_from_style(style_str: str) -> str:
    style_str = re.sub(r"background-image\s*:\s*url\([^)]*data:image/[^)]*\)\s*;?", "", style_str, flags=re.I)
    style_str = re.sub(r"background-size\s*:\s*cover\s*;?", "", style_str, flags=re.I)
    style_str = re.sub(r"background-position\s*:\s*center\s*;?", "", style_str, flags=re.I)
    return style_str.strip().rstrip(";")


def resolve_local_image(html_dir: Path, src: str, catalog: dict[Path, dict]) -> dict | None:
    if not src or src.startswith(("http://", "https://", "data:", "//")):
        return None
    clean_src = src.split("?")[0].split("#")[0]
    candidate = (html_dir / clean_src).resolve()
    if candidate in catalog:
        return catalog[candidate]
    # Fallback: if HTML points to logo-foo.jpg (relying on onerror -> .png), find existing sibling
    for ext in (".webp", ".png", ".jpg", ".jpeg", ".PNG", ".JPG", ".JPEG"):
        sib = candidate.with_suffix(ext)
        if sib.resolve() in catalog:
            return catalog[sib.resolve()]
    return None


def defer_heavy_head_scripts(html: str) -> str:
    def _patch_script(m: re.Match) -> str:
        open_tag = m.group(1)
        if any(lib in open_tag for lib in HEAVY_HEAD_LIBS):
            if not re.search(r"\b(defer|async)\b", open_tag, re.I):
                return open_tag[:-1] + " defer>" + m.group(2)
        return m.group(0)

    return re.sub(r"(<script\b[^>]*\bsrc=[^>]*>)(</script>)", _patch_script, html, flags=re.I)


def make_pdfs_click_to_load(html: str) -> str:
    def _replace_pdf(m: re.Match) -> str:
        pdf_url = m.group(1)
        pdf_hash = m.group(2) or "#toolbar=1&navpanes=0"
        full_url = f"{pdf_url}{pdf_hash}"
        return (
            f'<div class="lazy-pdf-placeholder" style="display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;height:100%;min-height:320px;gap:14px;'
            f'background:radial-gradient(circle,#121824 0%,#05070b 100%);padding:2rem;text-align:center;">'
            f'<div style="font-size:2.4rem;">📄</div>'
            f'<button type="button" onclick="var p=this.parentElement;'
            f"var o=document.createElement('object');o.data='{full_url}';"
            f"o.type='application/pdf';o.width='100%';o.height='100%';"
            f'p.replaceWith(o);" '
            f'style="padding:11px 24px;border-radius:999px;border:1px solid #00e5ff;'
            f'background:rgba(0,229,255,0.14);color:#00e5ff;font-family:monospace;'
            f'font-weight:700;cursor:pointer;">'
            f'▶ Charger l’aperçu PDF / Load PDF Preview</button>'
            f'<a href="{pdf_url}" target="_blank" rel="noopener" '
            f'style="color:#94a3b8;font-size:0.82rem;">Ouvrir dans un nouvel onglet / Open in new tab ↗</a>'
            f"</div>"
        )

    return OBJECT_PDF_RE.sub(_replace_pdf, html)


def process_html_file(
    html_path: Path,
    catalog: dict[Path, dict],
    lazy_pdf: bool,
    dry_run: bool,
) -> tuple[int, int]:
    original_html = html_path.read_text(encoding="utf-8")
    html = original_html

    # 1. Remove cache-defeating <meta http-equiv="Cache-Control" ...>
    html = META_NOCACHE_RE.sub("\n", html)

    # 2. Add defer to heavy synchronous <head> scripts (Three, D3, Plotly, Highlight)
    html = defer_heavy_head_scripts(html)

    # 3. Optionally convert eager dual-language <object> PDFs to click-to-load
    if lazy_pdf:
        html = make_pdfs_click_to_load(html)

    # 4. Mask <script>, <pre>, <code>, and HTML comments so code/LaTeX is untouched
    protected: list[str] = []

    def _mask(m: re.Match) -> str:
        idx = len(protected)
        protected.append(m.group(0))
        return f"__GH_PROTECTED_BLOCK_{idx}__"

    masked_html = PROTECTED_BLOCKS_RE.sub(_mask, html)

    is_blog_index = html_path.name.lower() == "blog.html"
    eager_budget = 2 if is_blog_index else 1
    seen_local_imgs = 0
    updated_imgs = 0
    updated_iframes = 0

    def _rewrite_img(m: re.Match) -> str:
        nonlocal seen_local_imgs, updated_imgs
        tag = m.group(0)
        src = get_attr(tag, "src")
        meta = resolve_local_image(html_path.parent, src or "", catalog)

        # Even for external images (e.g. YouTube thumbnails), ensure lazy + async decoding
        if meta is None:
            if get_attr(tag, "loading") is None:
                tag = set_attr(tag, "loading", "lazy")
            if get_attr(tag, "decoding") is None:
                tag = set_attr(tag, "decoding", "async")
            return tag

        seen_local_imgs += 1
        updated_imgs += 1

        rel_webp = os.path.relpath(meta["webp_path"], html_path.parent).replace("\\", "/")
        if not rel_webp.startswith("."):
            rel_webp = rel_webp  # e.g. assets/images/foo.webp from root index.html

        tag = set_attr(tag, "src", rel_webp)
        tag = set_attr(tag, "width", str(meta["width"]))
        tag = set_attr(tag, "height", str(meta["height"]))
        tag = set_attr(tag, "decoding", "async")

        if seen_local_imgs <= eager_budget:
            tag = set_attr(tag, "loading", "eager")
            tag = set_attr(tag, "fetchpriority", "high")
        else:
            tag = set_attr(tag, "loading", "lazy")

        # Embed Base64 LQIP unless image has transparency or mix-blend-mode
        existing_style = get_attr(tag, "style") or ""
        uses_blend = "mix-blend-mode" in existing_style.lower()

        if meta["lqip"] and not uses_blend:
            cleaned_style = clean_lqip_from_style(existing_style)
            lqip_css = (
                f"background-image:url('{meta['lqip']}');"
                f"background-size:cover;background-position:center;"
            )
            merged_style = f"{cleaned_style}; {lqip_css}".lstrip("; ").strip()
            tag = set_attr(tag, "style", merged_style)

            cls = get_attr(tag, "class") or ""
            if "lqip-img" not in cls.split():
                tag = set_attr(tag, "class", f"{cls} lqip-img".strip())

        return tag

    def _rewrite_iframe(m: re.Match) -> str:
        nonlocal updated_iframes
        tag = m.group(0)
        if get_attr(tag, "loading") is None:
            updated_iframes += 1
            tag = set_attr(tag, "loading", "lazy")
        return tag

    masked_html = IMG_TAG_RE.sub(_rewrite_img, masked_html)
    masked_html = IFRAME_TAG_RE.sub(_rewrite_iframe, masked_html)

    # Restore protected <script>, <pre>, <code>, and comment blocks verbatim
    for idx, block in enumerate(protected):
        masked_html = masked_html.replace(f"__GH_PROTECTED_BLOCK_{idx}__", block)

    # 5. Inject lightweight LQIP helper style/script into <head> (idempotent)
    if updated_imgs > 0 and LQIP_STYLE_ID not in masked_html:
        masked_html = re.sub(
            r"(</head>)",
            f"    {LQIP_HEAD_SNIPPET}\n\\1",
            masked_html,
            count=1,
            flags=re.IGNORECASE,
        )

    if masked_html != original_html and not dry_run:
        html_path.write_text(masked_html, encoding="utf-8")

    return updated_imgs, updated_iframes


def main():
    parser = argparse.ArgumentParser(description="Optimize GitHub Pages static blog & images.")
    parser.add_argument("--root", default=".", help="Path to repository root (default: current dir)")
    parser.add_argument("--max-width", type=int, default=1600, help="Max width for article images (px)")
    parser.add_argument("--logo-width", type=int, default=320, help="Max width for logo-* images (px)")
    parser.add_argument("--quality", type=int, default=82, help="WebP quality 1-100 (default: 82)")
    parser.add_argument("--lazy-pdf", action="store_true", help="Make inline <object> PDFs click-to-load")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without writing files")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    images_dir = root / "assets" / "images"
    pages_dir = root / "pages"

    print(f"=== 1. Optimizing Images in {images_dir} ===")
    catalog = optimize_images(
        images_dir=images_dir,
        max_width=args.max_width,
        logo_width=args.logo_width,
        quality=args.quality,
        dry_run=args.dry_run,
    )

    html_files = []
    if (root / "index.html").exists():
        html_files.append(root / "index.html")
    if pages_dir.exists():
        html_files.extend(sorted(pages_dir.glob("*.html")))

    print(f"=== 2. Updating {len(html_files)} HTML Files ===")
    for hp in html_files:
        imgs, iframes = process_html_file(
            html_path=hp,
            catalog=catalog,
            lazy_pdf=args.lazy_pdf,
            dry_run=args.dry_run,
        )
        rel = hp.relative_to(root)
        mode = "[DRY-RUN]" if args.dry_run else "[UPDATED]"
        print(f"  {mode} {str(rel):<42} ({imgs} imgs -> WebP+LQIP, {iframes} iframes -> lazy)")

    print("\nDone! Run `git status` and `git diff pages/` to inspect the changes before pushing.")


if __name__ == "__main__":
    main()