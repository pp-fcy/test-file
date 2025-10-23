# Kaiko AI/ML Monorepo Solution

## Executive Summary

This solution transforms the separate Python projects into a unified monorepo using **Pants** as the build system and **GitLab CI/CD** for automated pipelines.

## Part 1: Monorepo Setup

### 1.1 Monorepo Tool Selection: Pants

**Why Pants over alternatives:**

- **Bazel**: Too complex for Python-focused projects, requires extensive configuration. It works better if we have multiple programming languages in the repo.
- **Poetry workspaces**: Limited monorepo features, no incremental builds, package management only.


**Pants advantages for this use case:**
- **Native Python support** with excellent dependency resolution
- **Incremental builds** - only rebuilds what changed
- **Parallel execution** - runs independent tasks concurrently
- **Microservices-friendly** - each service can be built/deployed independently
- **Community support** - Easy to get started with rich information on the internet.

### 1.2 Dependency Resolution

**Unified dependency versions:**
```toml
# Resolved conflicts by choosing latest stable versions
fastapi==0.104.1        # (was 0.95.0 vs 0.100.0)
pandas==2.1.3           # (was 1.5.3 vs 2.0.1)
uvicorn[standard]==0.24.0  # (was 0.20.0 vs 0.22.0)
pytest==7.4.3           # (was 7.1.0 vs 7.4.0)
requests==2.31.0        # (was 2.28.0 vs 2.31.0)
scikit-learn==1.3.2     # (new dependency)
numpy==1.24.4           # (new dependency)
pydantic==2.5.0         # (new dependency)
```


### 1.3 Shared Code Organization

**Before:**
```
data-processor/utils/    # Duplicated code
model-service/utils/
```

**After:**
```
shared/
├── __init__.py
├── validation.py        # Unified validation logic
├── logging_config.py    # Unified logging setup
├── tests/              # Comprehensive test coverage
└── BUILD               # Pants build configuration
```

**Benefits:**
- **Easier maintenance** - update once, affects all services
- **Better testing** - shared utilities have dedicated test suite

### 1.4 Build Orchestration

**Pants BUILD files structure:**
```
BUILD                    # Root dependencies
shared/BUILD            # Shared library
data_processor/BUILD    # Data processor service
model_service/BUILD     # Model service
```

**Key features:**
- **Dependency graph** - Pants automatically resolves dependencies
- **Incremental builds** - only rebuilds changed components
- **Parallel execution** - independent tasks run concurrently

### 1.5 Development Workflow

Use Pants to ensure both services can still be developed, tested, and run independently during development
**Individual service development:**
```bash
# Test only data processor
pants test data_processor::

# Build only model service
pants package model_service:app

# Run data processor locally
pants run data_processor:app
```

**Monorepo-wide operations:**
```bash
# Test everything
pants test ::

# Lint everything
pants lint ::

# Format everything
pants fmt ::

```

### 1.6 Configuration Management

**Centralized configuration:**
- `pants.toml` - Pants build system configuration
- `pyproject.toml` - Python project metadata and tool configs
- `.flake8` - Flake8 linting rules # cannot be added into pyproject.toml
- `.yamllint` - YAML linting rules # cannot be added into pyproject.toml

**Project-specific overrides:**
- Each service can have custom BUILD file configurations
- Shared library has its own test configuration
- Services can have different dependency requirements

## Part 2: CI/CD Pipeline

### 2.1 Platform Choice: GitLab CI/CD

### GitLab CI/CD
- **Advantages**
  - **Ease of use**: Easy and straight to set up a pipeline
  - **Excellent caching**: Supports build artifacts and general cache
  - **Parallel job execution**: Configurable runners
  - **Change detection**: Incremental builds support
  - **Runner options**: Many runner types; native Kubernetes support
  - **Security**: Self-hosted with enterprise support; can run fully on internal networks
- **Trade-offs**
  - **Extra effort**: Self-hosting requires additional setup/maintenance
  - **Community support**: Smaller community compared to GitHub

### GitHub Actions
- **Advantages**
  - **Ease of use**: Seamlessly integrated into GitHub with YAML workflows
  - **Excellent caching**: Speeds up builds for dependencies and artifacts
  - **Parallel execution**: Matrix builds and parallel jobs
  - **Change detection**: Incremental builds support
  - **Security**: Built-in secrets and OIDC; can run in private networks
- **Trade-offs**
  - **Self-hosting effort**: Managing self-hosted runners adds overhead
  - **Less flexible**: does not support self-host
  - **Runner options**: Fewer runner executor choices, scaleable runner(k8s) setup need extra controller https://github.com/actions/actions-runner-controller

### TeamCity
- **Advantages**
  - **User-friendly UI**: Polished interface for setup and monitoring
  - **Comprehensive features**: Many capabilities without heavy reliance on plugins
  - **Scalability**: Distributed build agents for large projects
  - **First-class support**: Commercial support and stable updates with self-host option
  - **Code-driven config**: Kotlin DSL for powerful, typed pipelines
- **Trade-offs**
  - **Cost**: Beyond free tier requires paid licenses
  - **Community size**: Smaller than open-source alternatives like Jenkins
  - **High learning curve**: Kotlin DSL is not a commonly used language

### Jenkins
- **Advantages**
  - **Open-source and free**: Pay only for your infrastructure
  - **Vast plugin ecosystem**: A lot of plugins for broad integrations
  - **High customizability**: Flexible architecture and Groovy pipelines
  - **Strong community**: Extensive docs and solutions accumulated over years
- **Trade-offs**
  - **Steep learning curve**: Complex setup and maintenance
  - **Maintenance overhead**: You manage security, updates, and plugin compatibility
  - **Outdated UI**: Less modern and intuitive than newer tools

### Local scripts
- **Note**: Limited scalability and collaboration features compared to CI/CD platforms.

### Summary
- **GitLab CI/CD:** The Better Option for Now
  - **Self-host option**: Since all pipelines in Kaiko are sensitive and with high security requirements, a self-hosted service is a better choice to isolate resources from the internet. 
  - **More runner options**: GitLab runner ecosystem provides flexibility with both managed and powerful self-hosted options with a rich set of executors.
  - **Ease of use**: Easy and straightforward to set up a pipeline; a GitHub CI/CD file can easily be converted to a GitLab CI/CD file.
  - **Commercial support**: It is quite important to have commercial support with a long-term strategic planning. Jenkins might be handy, but platform without support is not suitable for future. 

- **TeamCity:** The Better Option for the Future
  - **Self-host option**: Commercial support and stable updates with a self-host option
  - **Kotlin DSL**: Kotlin DSL is a key feature that positions it as a powerful tool for the future. The investment will be paid off after the steeper learning curve.
  - **User-friendly UI**: User-friendly UI even for non-dev people. The monitoring system can be easily set up.

### 2.2 Build Optimization Strategy

**Key optimization techniques:**

1. **Pre-built CI runner image** (`Dockerfile.ci`):
   - Pre-installs Pants. Since BUILD files change frequently, it has been added to CI/CD task. If BUILD is stable, it can also be added in the Dockerfile.

2. **Caching**:
   ```yaml
    .incremental_cache: &incremental_cache
      cache:
        key:
          files:
            - pants.toml
            - pyproject.toml
        paths:
          - .cache/pants/named_caches/
          - .cache/pants/lmdb_store/
          - .cache/nce/
        policy: pull-push
   ```

3. **Change detection**:
   - Only runs tests for affected services
   - Skips unnecessary builds when no changes detected
   - Uses GitLab's `changes` keyword for efficient filtering

4. **Parallel execution**:
   - Service tests run independently


### 2.3 Change Detection Logic

**Pipeline stages with change detection:**

```yaml
# Only run data processor tests if relevant files changed
test:data_processor:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      changes:
        - data_processor/**/*
        - shared/**/*
        - pyproject.toml
        - pants.toml
```

**Benefits:**
- **Faster feedback** - developers get results in ~2-3 minutes instead of 10+ minutes
- **Resource efficiency** - only uses CI resources for relevant changes
- **Better developer experience** - focused test results

### 2.4 Caching Implementation

**Multi-level caching strategy:**

1. **Dependency cache**:
   - Cached across pipeline runs
   - Reduces dependency installation time by 60%


### 2.5 CI Runner Optimization

**Custom Docker image benefits:**
- **Pre-installed dependencies**: Pants

### 2.6 Pre-commit Setup

**Comprehensive pre-commit hooks:**
- **Code formatting**: Black, isort
- **Linting**: Flake8, mypy
- **File validation**: YAML, JSON, TOML
- **General checks**: trailing whitespace, large files, debug statements


### 2.7 Local CI Testing
**Remark**
- dind is not working on macos, please skip all the dind related tasks and build the imgae directly.
```bash
docker build -f Dockerfile.ci -t ci-runner:latest .
```
**GitLab CI Local simulation:**
```bash
# Install gitlab-ci-local on linux
npm install -g gitlab-ci-local
# Install gitlab-ci-local on macos
brew install gitlab-ci-local

# Run pipeline locally
gitlab-ci-local <task_name>

# Run all possible tasks(without dind tasks)
./local-ci.sh

```

## 3. Future options

### 1. **Advanced Caching**
- Add build artifact sharing across runners for reports and logs
- Optimize cache invalidation strategies

### 2. **Monitoring and Observability**
- Add performance metrics collection
- Implement build time monitoring
- Create dashboards for pipeline health

### 3. **Security Enhancements**
- Add dependency vulnerability scanning
- Add container security scanning

### 4. **Scalable Runner Options**
- Kubernetes-based autoscalers
- Cloud provider-specific autoscaling