# backend-cloud – Backend server 2 (Mini Project 4)

Cloud backend of my artist chatbot app (EE471 Mini Project 4). A small **Django** service that
runs in a **Docker container on a Linux VM in Azure** and processes the AI images that the
Flutter app sends with its **colorize** button.

## Endpoints

| Method | URL | Body | Answer |
|---|---|---|---|
| GET | `/` | – | service name, version, endpoints |
| GET | `/version` | – | `{"version": "1.0.0"}` |
| POST | `/get/resolution` | `{"image": "<base64 PNG>"}` (or a multipart file field `image`) | `{"width": 512, "height": 512, "mode": "RGB", "format": "PNG"}` |
| POST | `/convert/grayscale` | `{"image": "<base64 PNG>"}` (or a multipart file field `image`) | `{"image": "<base64 grayscale PNG>", "width": 512, "height": 512, "mode": "L"}` |

Base URL: `http://<VM-PUBLIC-IP>:8000`

## CI/CD

| Workflow | Trigger | What it does |
|---|---|---|
| `CI Linting` (`ci_linting.yaml`) | push / pull request to `main` | `ruff check`, `ruff format --check`, Django unit tests |
| `CI Semantic Versioning` (`ci_version.yaml`) | after `CI Linting` passed on `main` | semantic-release: reads the conventional commits, writes `VERSION` + `CHANGELOG.md`, creates the tag and GitHub release |
| `CD Deploy to Cloud VM` (`cd_deploy.yaml`) | after `CI Semantic Versioning` | SSH into the VM, pull `main`, `docker build` the image tagged with the version, restart the container on port 8000 |

Secrets used by the CD workflow: `VM_HOST` (public IP), `VM_USER` (`azureuser`), `VM_SSH_KEY`
(private SSH key of the VM).

## Run locally

```
pip install -r requirements.txt
python manage.py test
python manage.py runserver 0.0.0.0:8000
```

or with Docker:

```
docker build -t backend-cloud .
docker run -p 8000:8000 backend-cloud
```

## Logs on the VM

```
docker logs -f backend-cloud
```
