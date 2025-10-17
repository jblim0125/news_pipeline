# News Data Pipeline Application Makefile

# 변수 정의
DOCKER_REGISTRY ?= repo.iris.tools/graphio-dev
IMAGE_NAME ?= news-data-pipeline
IMAGE_TAG ?= latest
FULL_IMAGE_NAME = $(DOCKER_REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)

.PHONY: help install install-dev clean test run \
        docker-build docker-push docker-run 

# Default target
help:
	@echo "News Data Pipeline Application Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  install           - Install production dependencies and package"
	@echo "  install-dev       - Install development dependencies and package in editable mode"
	@echo "  clean             - Remove build artifacts and cache files"
	@echo "  test              - Run tests"
	@echo "  run               - Run the application with dev config"
	@echo ""
	@echo "Docker targets:"
	@echo "  docker-build      - Build Docker image"
	@echo "  docker-push       - Push Docker image to registry"
	@echo "  docker-run        - Run Docker container locally"
	@echo ""
	@echo "Variables:"
	@echo "  DOCKER_REGISTRY   - Docker registry (default: repo.iris.tools/graphio-dev)"
	@echo "  IMAGE_NAME        - Docker image name (default: news-data-pipeline)"
	@echo "  IMAGE_TAG         - Docker image tag (default: latest)"
	@echo ""

# Install production dependencies and package
install:
	@echo "Installing production dependencies and package..."
	@pip install --upgrade pip
	@pip install -e .
	@echo "Production installation completed successfully!"

# Install development dependencies and package in editable mode
install-dev:
	@echo "Installing development dependencies and package in editable mode..."
	@pip install --upgrade pip
	@pip install -e .[dev]
	@echo "Development installation completed successfully!"

# Run tests
test:
	@echo "Running tests..."
	@if command -v pytest >/dev/null 2>&1; then \
		pytest tests/ -v; \
	elif command -v python >/dev/null 2>&1; then \
		python -m pytest tests/ -v; \
	else \
		echo "pytest not found. Please install pytest first."; \
		exit 1; \
	fi

# Run the application
run:
	@echo "Running news data pipeline application with dev config..."
	@python -m mobigen.main -c config/config.dev.yml

# Clean build artifacts and cache
clean:
	@echo "Cleaning build artifacts and cache..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf .mypy_cache/
	rm -rf .tox/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name "*~" -delete 2>/dev/null || true
	@echo "Clean completed!"

# Docker targets
docker-build:
	@echo "Building Docker image: $(FULL_IMAGE_NAME)"
	@docker buildx build --platform linux/amd64 -t $(FULL_IMAGE_NAME) .
	@echo "Docker image built successfully!"

docker-push: docker-build
	@echo "Pushing Docker image: $(FULL_IMAGE_NAME)"
	@docker push $(FULL_IMAGE_NAME)
	@echo "Docker image pushed successfully!"

docker-run:
	@echo "Running Docker container: $(FULL_IMAGE_NAME)"
	@docker run --rm -it \
		-v $(PWD)/config:/app/config:ro \
		-v $(PWD)/logs:/app/logs \
		-e OPENAI_API_KEY=$${OPENAI_API_KEY} \
		$(FULL_IMAGE_NAME)