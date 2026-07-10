.PHONY: install run test clean

install:
	pip install --upgrade pip setuptools wheel
	pip install -r requirements.txt

run:
	streamlit run src/app/app.py

test:
	python -m pytest -q

clean:
	rm -rf .venv
	rm -rf __pycache__
	rm -rf src/**/__pycache__
	rm -rf tests/__pycache__
	rm -rf scripts/__pycache__
	rm -rf .pytest_cache
	rm -rf logs/*.log
	rm -f data/encrypted/*_encrypted.png
	rm -f data/encrypted/*_metadata.json
	rm -f data/decrypted/*_decrypted.png
