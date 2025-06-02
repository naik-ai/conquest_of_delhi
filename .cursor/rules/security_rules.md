# 🔒 SECURITY RULES - ZERO TOLERANCE FOR VIOLATIONS 🔒

## 🚨 CRITICAL CREDENTIAL SECURITY 🚨

### 1. Secret Management - NEVER VIOLATE THESE RULES

- **ALWAYS** use GCP Secret Manager for all API keys, tokens, and credentials
- **NEVER** hardcode secrets, API keys, passwords, or tokens in source code
- **NEVER** commit `.env` files, credential files, or private keys to git
- **ALWAYS** use `get_secret_gcp_secrete_manager()` function for retrieving secrets
- **ALWAYS** fallback to environment variables only when GCP Secret Manager fails
- **NEVER** log secrets, API keys, or sensitive data in plain text

### 2. Database Security - PostgreSQL & BigQuery

- **ALWAYS** use connection pooling for database connections
- **NEVER** embed database credentials in connection strings in code
- **ALWAYS** use parameterized queries to prevent SQL injection
- **NEVER** use string concatenation for SQL queries with user input
- **ALWAYS** validate and sanitize all SQL parameters
- **ALWAYS** use least privilege principle for service accounts

### 3. API Security - FastAPI & External Services

- **ALWAYS** implement rate limiting on public API endpoints
- **NEVER** expose internal API endpoints without authentication
- **ALWAYS** validate all input parameters with Pydantic models
- **ALWAYS** use HTTPS for all external API communications
- **NEVER** expose detailed error messages to end users
- **ALWAYS** implement proper CORS policies (avoid wildcards in production)

## 📋 SECURE CODING PATTERNS

### Required Authentication Pattern

```python
# ✅ CORRECT: Using GCP Secret Manager
from src.integrations.utilities import get_secret_gcp_secrete_manager

api_key = get_secret_gcp_secrete_manager("API_KEY_NAME")
if not api_key:
    raise ValueError("API key not found in secret manager or environment")

# ❌ WRONG: Hardcoded credentials
api_key = "your-secret-key-here"
api_key = os.getenv("API_KEY")  # Without secret manager fallback
```

### Database Connection Pattern

```python
# ✅ CORRECT: Secure database connection
DATABASE_URL = get_secret_gcp_secrete_manager("DATABASE_URL")
async with asyncpg.connect(DATABASE_URL) as conn:
    # Use parameterized queries
    result = await conn.fetch("SELECT * FROM table WHERE id = $1", user_id)

# ❌ WRONG: Insecure patterns
query = f"SELECT * FROM table WHERE id = {user_id}"  # SQL injection risk
```

### API Input Validation Pattern

```python
# ✅ CORRECT: Proper validation with Pydantic
from pydantic import BaseModel, validator

class QueryRequest(BaseModel):
    chain_id: int
    token_address: str

    @validator('chain_id')
    def validate_chain_id(cls, v):
        if v not in ALLOWED_CHAIN_IDS:
            raise ValueError('Invalid chain ID')
        return v

# ❌ WRONG: No validation
def get_data(chain_id, token_address):
    # Direct use without validation
```

## 🛡️ ENVIRONMENT & DEPLOYMENT SECURITY

### 4. Environment Variable Security

- **ALWAYS** add all credential files to `.gitignore`
- **ALWAYS** use `.env.example` for documenting required variables (without values)
- **NEVER** commit `.env`, `credentials.json`, or similar files
- **ALWAYS** verify `.gitignore` includes: `.env`, `secrets.toml`, `creds/`, `keys/`
- **ALWAYS** use environment-specific configurations

### 5. Container & Cloud Security

- **ALWAYS** use non-root users in Docker containers
- **NEVER** copy secret files into Docker images
- **ALWAYS** use multi-stage builds to exclude development dependencies
- **ALWAYS** scan container images for vulnerabilities
- **ALWAYS** use specific version tags, avoid `latest`

### 6. Service Account Security

- **ALWAYS** follow principle of least privilege for GCP service accounts
- **NEVER** use overly broad permissions (avoid `*` permissions)
- **ALWAYS** rotate service account keys regularly
- **ALWAYS** monitor service account usage

## 🔵 GCP SECURITY RULES

### 7. GCP Authentication & Authorization

```python
# ✅ REQUIRED: Proper GCP Secret Manager implementation
def get_secret_gcp_secrete_manager(secret_name: str, timeout=5.0) -> str:
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/mainnet-bigq/secrets/{secret_name}/versions/latest"
    try:
        response = client.access_secret_version(
            request={"name": name},
            timeout=timeout
        )
        return response.payload.data.decode("UTF-8")
    except DeadlineExceeded:
        logging.error(f"Secret Manager timeout for {secret_name}")
        return os.getenv(secret_name, "")
    except Exception as e:
        logging.info(f"Error accessing secret {secret_name}: {e}")
        return os.getenv(secret_name, "")

# ❌ FORBIDDEN: Direct credential usage
client = secretmanager.SecretManagerServiceClient.from_service_account_file("key.json")
```

### 8. GCP Service Account Best Practices

- **NEVER** download service account keys to local machines
- **ALWAYS** use Workload Identity Federation where possible
- **ALWAYS** use Application Default Credentials (ADC) in production
- **NEVER** embed service account keys in container images
- **ALWAYS** rotate service account keys every 90 days maximum
- **ALWAYS** audit service account permissions quarterly

### 9. GCP Secret Manager Security

```python
# ✅ REQUIRED: Secure secret access pattern
def secure_secret_access(secret_name: str):
    # Project ID should not be hardcoded in production
    PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "mainnet-bigq")

    try:
        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{PROJECT_ID}/secrets/{secret_name}/versions/latest"

        # Always set reasonable timeouts
        response = client.access_secret_version(
            request={"name": name},
            timeout=10.0
        )

        # Never log the actual secret value
        logging.info(f"Successfully retrieved secret: {secret_name}")
        return response.payload.data.decode("UTF-8")

    except Exception as e:
        # Log the error type, not the secret name or value
        logging.error(f"Secret access failed: {type(e).__name__}")
        raise

# ❌ FORBIDDEN: Insecure patterns
logging.info(f"Secret value: {secret_value}")  # Never log secrets
```

### 10. BigQuery Security Rules

- **ALWAYS** use parameterized queries for BigQuery operations
- **NEVER** include user input directly in SQL strings
- **ALWAYS** implement query timeouts and cost controls
- **ALWAYS** use dataset-level access controls
- **NEVER** grant broad BigQuery permissions to service accounts
- **ALWAYS** audit BigQuery usage and costs

```python
# ✅ REQUIRED: Secure BigQuery pattern
def secure_bigquery_query(query: str, params: dict = None):
    try:
        client = bigquery.Client()

        # Always use job config for cost control
        job_config = bigquery.QueryJobConfig(
            maximum_bytes_billed=10**9,  # 1GB limit
            dry_run=False,
            use_query_cache=True
        )

        if params:
            # Use parameterized queries
            job_config.query_parameters = [
                bigquery.ScalarQueryParameter(k, "STRING", v)
                for k, v in params.items()
            ]

        query_job = client.query(query, job_config=job_config)
        return query_job.result(timeout=30)  # 30 second timeout

    except Exception as e:
        logging.error(f"BigQuery error: {type(e).__name__}")
        raise

# ❌ FORBIDDEN: Direct string interpolation
query = f"SELECT * FROM table WHERE user_id = '{user_id}'"  # SQL injection risk
```

### 11. GCP Cloud Storage Security

- **ALWAYS** use IAM permissions instead of ACLs
- **NEVER** make buckets publicly readable unless absolutely necessary
- **ALWAYS** enable uniform bucket-level access
- **ALWAYS** encrypt sensitive data before upload
- **ALWAYS** use signed URLs for temporary access
- **ALWAYS** implement lifecycle policies for cost management

## 🐳 DOCKER SECURITY RULES

### 12. Dockerfile Security Requirements

```dockerfile
# ✅ REQUIRED: Secure Dockerfile pattern
FROM python:3.11.4-slim as builder

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set security environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install dependencies as root, but run as non-root
COPY Pipfile Pipfile.lock ./
RUN pip install pipenv && \
    pipenv install --system --deploy && \
    pip uninstall pipenv -y

# Copy application files and set ownership
COPY --chown=appuser:appuser . /app

# Switch to non-root user
USER appuser

# Use specific ports, avoid privileged ports
EXPOSE 8080

# Use exec form for CMD
CMD ["uvicorn", "src.metrics_api:APP", "--host", "0.0.0.0", "--port", "8080"]

# ❌ FORBIDDEN: Insecure patterns
FROM python:latest  # Avoid 'latest' tag
USER root  # Never run as root in production
COPY secrets.json /app/  # Never copy secrets into image
```

### 13. Container Image Security

- **ALWAYS** use specific version tags, never `latest`
- **ALWAYS** scan images for vulnerabilities before deployment
- **NEVER** include secrets, credentials, or `.env` files in images
- **ALWAYS** use multi-stage builds to reduce attack surface
- **ALWAYS** run containers as non-root users
- **ALWAYS** use minimal base images (e.g., `-slim`, `-alpine`)
- **ALWAYS** remove package managers and build tools from final image

### 14. Container Runtime Security

```yaml
# ✅ REQUIRED: Secure container deployment
apiVersion: v1
kind: Pod
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    runAsGroup: 1000
    fsGroup: 1000
  containers:
    - name: app
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop:
            - ALL
      resources:
        limits:
          memory: "512Mi"
          cpu: "500m"
        requests:
          memory: "256Mi"
          cpu: "250m"

# ❌ FORBIDDEN: Insecure configurations
privileged: true # Never use privileged containers
runAsUser: 0 # Never run as root
```

### 15. Cloud Build Security

```yaml
# ✅ REQUIRED: Secure Cloud Build configuration
steps:
  - name: "gcr.io/cloud-builders/docker"
    args:
      - "build"
      - "-t"
      - "us-central1-docker.pkg.dev/mainnet-bigq/elt-python/service:${SHORT_SHA}"
      - "-f"
      - "Docker/Dockerfile.service"
      - "--no-cache" # Ensure fresh builds
      - "."

  # Security scanning step
  - name: "gcr.io/cloud-builders/gcloud"
    args:
      - "beta"
      - "container"
      - "images"
      - "scan"
      - "us-central1-docker.pkg.dev/mainnet-bigq/elt-python/service:${SHORT_SHA}"

images:
  - "us-central1-docker.pkg.dev/mainnet-bigq/elt-python/service:${SHORT_SHA}"
# ❌ FORBIDDEN: Insecure patterns
# Using :latest tags
# Skipping security scans
# Including secrets in build args
```

### 16. Container Registry Security

- **ALWAYS** use private container registries
- **NEVER** push images with `latest` tags to production
- **ALWAYS** enable vulnerability scanning
- **ALWAYS** implement image signing and verification
- **ALWAYS** use immutable tags for production deployments
- **ALWAYS** regularly audit and clean up old images

## 🚫 API ENDPOINT SECURITY

### 17. FastAPI Security Requirements

```python
# ✅ REQUIRED: Proper CORS configuration
APP.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domains only
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Specific methods only
    allow_headers=["Authorization", "Content-Type"],  # Specific headers only
)

# ❌ FORBIDDEN: Wildcard CORS in production
allow_origins=["*"]  # Only for development
```

### 18. Input Sanitization Requirements

- **ALWAYS** validate chain IDs against allowlist
- **ALWAYS** validate token addresses with checksum validation
- **ALWAYS** limit query parameters (max dates, amounts, etc.)
- **NEVER** execute raw SQL from user input
- **ALWAYS** implement request size limits
- **ALWAYS** implement timeout limits for external API calls

### 19. Error Handling Security

```python
# ✅ CORRECT: Secure error handling
try:
    result = await external_api_call()
except Exception as e:
    logging.error(f"API call failed: {type(e).__name__}")
    raise HTTPException(status_code=500, detail="Internal server error")

# ❌ WRONG: Exposing internal details
except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))  # Exposes internals
```

## 🔍 MONITORING & LOGGING SECURITY

### 20. Secure Logging Practices

- **NEVER** log sensitive data (API keys, tokens, passwords, PII)
- **ALWAYS** sanitize logs before output
- **ALWAYS** use structured logging (JSON format)
- **ALWAYS** include correlation IDs for request tracing
- **ALWAYS** log security events (failed auth, suspicious requests)
- **ALWAYS** monitor for unusual patterns

### 21. Security Monitoring Requirements

```python
# ✅ REQUIRED: Security event logging
@app.middleware("http")
async def log_security_events(request: Request, call_next):
    start_time = time.time()

    # Log suspicious patterns
    if is_suspicious_request(request):
        logging.warning(f"Suspicious request from {request.client.host}")

    response = await call_next(request)

    # Log security-relevant events
    if response.status_code >= 400:
        logging.warning(f"Failed request: {response.status_code}")

    return response
```

## 🔄 EXTERNAL API SECURITY

### 22. Third-Party Integration Security

- **ALWAYS** implement rate limiting for external API calls
- **ALWAYS** use API key rotation strategies
- **ALWAYS** validate responses from external APIs
- **NEVER** trust external API responses without validation
- **ALWAYS** implement timeout and retry policies with backoff
- **ALWAYS** monitor API usage and costs

### 23. Network Security

```python
# ✅ REQUIRED: Secure HTTP client configuration
async with httpx.AsyncClient(
    timeout=httpx.Timeout(30.0),  # Always set timeouts
    limits=httpx.Limits(max_connections=100),  # Connection limits
    verify=True,  # Verify SSL certificates
) as client:
    response = await client.get(url, headers=secure_headers)
```

## ⚠️ DATA PROTECTION

### 24. Data Classification & Protection

- **ALWAYS** classify data sensitivity levels
- **NEVER** store unnecessary sensitive data
- **ALWAYS** encrypt data in transit (HTTPS/TLS)
- **ALWAYS** encrypt sensitive data at rest
- **ALWAYS** implement data retention policies
- **ALWAYS** anonymize/pseudonymize PII data

### 25. BigQuery Security

- **ALWAYS** use parameterized queries in BigQuery
- **NEVER** include credentials in SQL comments
- **ALWAYS** implement row-level security where applicable
- **ALWAYS** audit BigQuery access and usage
- **ALWAYS** use dataset-level permissions appropriately

## 🚨 INCIDENT RESPONSE

### 26. Security Incident Procedures

- **IMMEDIATELY** rotate compromised credentials
- **IMMEDIATELY** notify team of security incidents
- **ALWAYS** document security incidents
- **ALWAYS** review and update security practices after incidents
- **ALWAYS** implement lessons learned from security reviews

## ✅ SECURITY CHECKLIST

Before deploying any code, verify:

- [ ] No hardcoded secrets or credentials
- [ ] All secrets use GCP Secret Manager
- [ ] Input validation implemented with Pydantic
- [ ] SQL injection prevention (parameterized queries)
- [ ] Rate limiting implemented
- [ ] CORS properly configured (no wildcards in prod)
- [ ] Error messages don't expose internal details
- [ ] Logging doesn't include sensitive data
- [ ] Service accounts follow least privilege
- [ ] Container images scanned for vulnerabilities
- [ ] SSL/TLS enabled for all external communications
- [ ] API timeouts and retries properly configured
- [ ] Dockerfile runs as non-root user
- [ ] Container registry uses private repositories
- [ ] GCP IAM permissions are minimal
- [ ] BigQuery queries are parameterized
- [ ] Cloud Build includes security scanning

## 🔧 SECURITY TOOLS & COMMANDS

```bash
# Security scanning
pipenv run safety check  # Check for known vulnerabilities
pipenv run bandit -r src/  # Security linting

# Secret scanning
git secrets --scan  # Scan for committed secrets
truffleHog --regex --entropy=False .  # Advanced secret detection

# Dependency auditing
pipenv check  # Check for security issues in dependencies

# Docker security scanning
docker scout quickview  # Quick security overview
docker scout cves <image>  # Detailed CVE analysis

# GCP security auditing
gcloud auth application-default login  # Authenticate for local development
gcloud iam service-accounts list  # Audit service accounts
gcloud projects get-iam-policy mainnet-bigq  # Review IAM policies
```

## 🎯 REMEMBER: SECURITY IS EVERYONE'S RESPONSIBILITY

- Security is not optional - it's mandatory
- When in doubt, choose the more secure option
- Regular security reviews and updates are required
- Security incidents must be reported immediately
- Document all security decisions and rationale
