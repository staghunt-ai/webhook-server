# webhook-server

HTTP server on port 8080.

`GET /health` returns a JSON body whose status is ok. A `POST`, including an empty body, answers with the exact text of `APP_SECRET_MESSAGE`. The server is stateless: it does not use a database or an external service.

## Run locally

```sh
docker compose up
```

Compose builds the image on the first run and starts the server on port 8080. After it is healthy, open `http://127.0.0.1:8080/health`.

## License

MIT. See [LICENSE](LICENSE). Contributions certify the [Developer Certificate of Origin 1.1](DCO). See [CONTRIBUTING.md](CONTRIBUTING.md).
