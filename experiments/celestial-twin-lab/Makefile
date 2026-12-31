.PHONY: sim viz test qa clean
sim:
	bash ./run_experiments.sh
viz:
	docker compose --profile sim --profile viz up --build
test:
	docker compose run --rm lab-physics -m pytest -q /app/scripts/test_celestial_twin.py
qa:
	python3 ../scripts/build_and_qa_celestial.py --parts-dir ../parts --out ../pages/jumeau-numerique-celeste.html
clean:
	docker compose --profile sim --profile viz --profile audit down -v --remove-orphans
