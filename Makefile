dev:
	python3 src/main.py

freeze:
	pip freeze > requirements.txt


# curl localhost:8000/util/init 
# curl localhost:8000/enrich-movies
init-enrichment:
	curl -X GET "localhost:8000/util/init" -H  "accept: application/json" && \
	curl -X GET "localhost:8000/enrich-movies" -H  "accept: application/json"

# curl localhost:8000/util/generate-markdown
# curl localhost:8000/util/init-rag
init-rag:
	curl -X GET "localhost:8000/util/generate-markdown" -H  "accept: application/json" && \
	curl -X GET "localhost:8000/util/init-rag" -H  "accept: application/json"

# curl localhost:8000/util/reset-enriched
reset:
	curl -X GET "localhost:8000/util/reset-enriched" -H  "accept: application/json"

suggest:
	curl -X 'GET' \
  'http://localhost:8000/movie/suggest/?query=I%20like%20batman%2C%20suggest%20a%20movie%20i%20might%20enjoy' \
  -H 'accept: application/json'

# Deletes the stuff in .generated
dump-generated:
	rm -rf .generated && mkdir .generated


