"""
Sketion Brand & Technology Registry (v11.0 GA - Pure Vector & Badges)
Reconocimiento y estilización de más de 65 marcas y tecnologías del ecosistema tech/fintech/cloud/AI.
100% LIBRE DE EMOJIS: Utiliza exclusivamente códigos cromáticos oficiales de marca,
tags técnicos y badges vectoriales con coincidencia estricta por límites de palabra (Word Boundaries).
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional, List
import re


@dataclass
class BrandSpec:
    brand_id: str
    display_name: str
    category: str
    brand_color: str
    bg_color: str
    vector_icon: str
    tech_tags: List[str]


class BrandRegistry:
    """Registro de marcas, productos y plataformas tecnológicas reconocidas por Sketion."""

    _BRANDS: Dict[str, BrandSpec] = {
        # 1. CLOUD & INFRAESTRUCTURA
        "aws": BrandSpec("aws", "Amazon Web Services", "CLOUD", "#FF9900", "#FFF9EE", "aws", ["EC2", "ALB", "S3", "EKS", "Lambda"]),
        "gcp": BrandSpec("gcp", "Google Cloud Platform", "CLOUD", "#4285F4", "#EFF6FF", "cloud", ["GKE", "BigQuery", "PubSub", "Cloud Run"]),
        "azure": BrandSpec("azure", "Microsoft Azure", "CLOUD", "#0089D6", "#EFF8FF", "cloud", ["AKS", "CosmosDB", "Azure Functions"]),
        "cloudflare": BrandSpec("cloudflare", "Cloudflare", "SECURITY_EDGE", "#F38020", "#FFF7ED", "shield", ["Cloudflare WAF", "DDoS", "CDN", "Cloudflare Workers"]),
        "digitalocean": BrandSpec("digitalocean", "DigitalOcean", "CLOUD", "#0080FF", "#EFF6FF", "cloud", ["Droplets", "DOKS"]),
        "vercel": BrandSpec("vercel", "Vercel Cloud", "FRONTEND_CLOUD", "#000000", "#F8FAFC", "cdn", ["Edge Network", "Vercel"]),
        "netlify": BrandSpec("netlify", "Netlify", "FRONTEND_CLOUD", "#00AD9F", "#ECFDF5", "cdn", ["JAMstack", "Edge Functions"]),

        # 2. CONTENEDORES & ORQUESTACIÓN
        "kubernetes": BrandSpec("kubernetes", "Kubernetes (K8s)", "ORCHESTRATION", "#326CE5", "#EFF6FF", "kubernetes", ["Kubernetes", "K8s", "Pods", "Ingress"]),
        "docker": BrandSpec("docker", "Docker Containers", "CONTAINER", "#2496ED", "#EFF6FF", "docker", ["Docker", "Containers", "Dockerfile"]),
        "helm": BrandSpec("helm", "Helm Package Manager", "PACKAGE_MGR", "#0F1689", "#EFF6FF", "pod", ["Helm Charts", "Helm"]),
        "terraform": BrandSpec("terraform", "HashiCorp Terraform", "IAC", "#7B42BC", "#F5EEFF", "pipeline", ["Terraform", "HCL", "Terraform State"]),
        "ansible": BrandSpec("ansible", "Red Hat Ansible", "AUTOMATION", "#EE0000", "#FFF5F5", "pipeline", ["Playbooks", "Ansible"]),
        "vault": BrandSpec("vault", "HashiCorp Vault", "SECURITY_SECRETS", "#000000", "#F8FAFC", "shield", ["HashiCorp Vault", "Secrets Management", "KMS"]),

        # 3. CI/CD & CONTROL DE VERSIONES
        "github": BrandSpec("github", "GitHub Enterprise", "VCS_CICD", "#181717", "#F8FAFC", "git-branch", ["GitHub Actions", "GitHub", "Pull Request"]),
        "gitlab": BrandSpec("gitlab", "GitLab CI/CD", "VCS_CICD", "#FC6D26", "#FFF7ED", "git-branch", ["GitLab CI", "GitLab"]),
        "argocd": BrandSpec("argocd", "ArgoCD GitOps", "GITOPS", "#EF7B4D", "#FFF7ED", "sync", ["GitOps Sync", "ArgoCD"]),
        "jenkins": BrandSpec("jenkins", "Jenkins Automation", "CICD", "#D33833", "#FFF5F5", "pipeline", ["Jenkinsfile", "Jenkins"]),

        # 4. BASES DE DATOS & STORAGE
        "postgresql": BrandSpec("postgresql", "PostgreSQL", "DATABASE_ACID", "#336791", "#EFF6FF", "postgres", ["PostgreSQL", "Postgres", "PgSQL"]),
        "aurora": BrandSpec("aurora", "AWS Aurora PostgreSQL", "DATABASE_ACID", "#336791", "#EFF6FF", "postgres", ["Aurora", "Aurora PostgreSQL"]),
        "redis": BrandSpec("redis", "Redis In-Memory", "CACHE_KEYVALUE", "#DC382D", "#FFF5F2", "redis", ["Redis", "Redlock", "In-Memory"]),
        "mongodb": BrandSpec("mongodb", "MongoDB Document DB", "NOSQL", "#47A248", "#F0FDF4", "database", ["MongoDB", "BSON", "Mongo Atlas"]),
        "clickhouse": BrandSpec("clickhouse", "ClickHouse OLAP", "DATABASE_OLAP", "#FFCC00", "#FFFBEB", "sql", ["ClickHouse", "Columnar"]),
        "dynamodb": BrandSpec("dynamodb", "Amazon DynamoDB", "NOSQL", "#4053D6", "#EEF2FF", "database", ["DynamoDB"]),
        "minio": BrandSpec("minio", "MinIO Object Storage", "STORAGE_S3", "#C72C48", "#FFF5F5", "minio", ["MinIO", "S3 Compatible"]),
        "snowflake": BrandSpec("snowflake", "Snowflake Data Cloud", "DATA_WAREHOUSE", "#29B5E8", "#F0F9FF", "database", ["Snowflake", "Snowpipe"]),
        "supabase": BrandSpec("supabase", "Supabase Backend", "BAAS", "#3ECF8E", "#ECFDF5", "database", ["Supabase", "Realtime Auth"]),
        "firebase": BrandSpec("firebase", "Google Firebase", "BAAS", "#FFCA28", "#FFFBEB", "server", ["Firebase", "Firestore"]),
        "neon": BrandSpec("neon", "Neon Serverless Postgres", "DATABASE_SERVERLESS", "#00E599", "#ECFDF5", "database", ["Serverless Postgres", "Branching"]),
        "pinecone": BrandSpec("pinecone", "Pinecone Vector DB", "VECTOR_DATABASE", "#000000", "#F8FAFC", "database", ["Vector Search", "Embeddings"]),
        "qdrant": BrandSpec("qdrant", "Qdrant Vector Engine", "VECTOR_DATABASE", "#DC2626", "#FFF5F5", "database", ["Vector Similarity", "HNSW"]),
        "chroma": BrandSpec("chroma", "Chroma Vector Database", "VECTOR_DATABASE", "#FF6B6B", "#FFF5F5", "database", ["Local Embeddings", "AI Retrieval"]),

        # 5. STREAMING, QUEUES & PROCESAMIENTO
        "kafka": BrandSpec("kafka", "Apache Kafka", "STREAMING", "#231F20", "#F8FAFC", "queue", ["Kafka", "MirrorMaker", "Event Bus"]),
        "rabbitmq": BrandSpec("rabbitmq", "RabbitMQ Message Broker", "QUEUE", "#FF6600", "#FFF7ED", "queue", ["RabbitMQ", "AMQP", "Exchanges"]),
        "flink": BrandSpec("flink", "Apache Flink", "STREAM_PROCESSING", "#E65243", "#FFF5F2", "queue", ["Flink", "Stateful Stream"]),
        "spark": BrandSpec("spark", "Apache Spark", "DATA_PROCESSING", "#E25A1C", "#FFF7ED", "pipeline", ["PySpark", "RDD", "Spark SQL"]),
        "nats": BrandSpec("nats", "NATS.io Messaging", "MESSAGING", "#27AAE1", "#EFF9FF", "queue", ["JetStream", "NATS"]),

        # 6. FINTECH & PAGOS
        "stripe": BrandSpec("stripe", "Stripe Payments", "PAYMENTS", "#635BFF", "#EEF2FF", "card", ["Stripe Checkout", "Stripe Billing"]),
        "visa": BrandSpec("visa", "Visa Direct Switch", "PAYMENT_NETWORK", "#1A1F71", "#EFF6FF", "card", ["ISO 8583", "Visa"]),
        "mastercard": BrandSpec("mastercard", "Mastercard Switch", "PAYMENT_NETWORK", "#EB001B", "#FFF5F2", "card", ["Mastercard"]),
        "paypal": BrandSpec("paypal", "PayPal Holdings", "WALLET", "#003087", "#EFF6FF", "card", ["PayPal"]),
        "plaid": BrandSpec("plaid", "Plaid Open Banking", "OPEN_BANKING", "#000000", "#F8FAFC", "api", ["Plaid", "Open Banking"]),
        "apple_pay": BrandSpec("apple_pay", "Apple Pay", "WALLET", "#000000", "#F8FAFC", "card", ["Apple Pay", "Secure Enclave"]),
        "google_pay": BrandSpec("google_pay", "Google Pay", "WALLET", "#4285F4", "#EFF6FF", "card", ["Google Pay"]),
        "pix": BrandSpec("pix", "PIX Banco Central", "INSTANT_RAIL", "#0F766E", "#ECFDF5", "card", ["PIX"]),
        "bancolombia": BrandSpec("bancolombia", "Bancolombia", "BANKING", "#92400E", "#FFFBEB", "card", ["Bancolombia", "Botón Bancolombia"]),
        "nequi": BrandSpec("nequi", "Nequi Pagos", "WALLET", "#BE185D", "#FDF2F8", "phone", ["Nequi"]),
        "wompi": BrandSpec("wompi", "Wompi Pasarela", "PAYMENTS", "#2C2A29", "#F8FAFC", "card", ["Wompi", "Wompi PSE"]),
        "pse": BrandSpec("pse", "PSE Pagos Seguros", "BANK_TRANSFER", "#004B87", "#EFF6FF", "card", ["PSE", "ACH Colombia"]),
        "mercadopago": BrandSpec("mercadopago", "Mercado Pago", "PAYMENTS", "#0369A1", "#EFF9FF", "card", ["MercadoPago", "Mercado Pago"]),

        # 7. OBSERVABILIDAD & SRE
        "prometheus": BrandSpec("prometheus", "Prometheus Telemetry", "MONITORING", "#E6522C", "#FFF7ED", "monitoring", ["Prometheus"]),
        "grafana": BrandSpec("grafana", "Grafana Labs", "VISUALIZATION", "#F46800", "#FFF7ED", "monitoring", ["Grafana"]),
        "pagerduty": BrandSpec("pagerduty", "PagerDuty Incident Management", "ALERTING", "#06AC38", "#F0FDF4", "alert", ["PagerDuty"]),
        "datadog": BrandSpec("datadog", "Datadog Cloud Monitoring", "APM", "#632CA6", "#F5EEFF", "monitoring", ["Datadog"]),
        "elasticsearch": BrandSpec("elasticsearch", "Elasticsearch Kibana", "SEARCH_LOGS", "#005571", "#EFF8FF", "search", ["Elasticsearch", "Kibana", "ELK"]),
        "opentelemetry": BrandSpec("opentelemetry", "OpenTelemetry (OTel)", "TRACING", "#000000", "#F8FAFC", "monitoring", ["OpenTelemetry", "OTel"]),
        "sentry": BrandSpec("sentry", "Sentry Error Tracking", "ERROR_TRACKING", "#362D59", "#FAF5FF", "alert", ["Sentry"]),

        # 8. FRAMEWORKS, LENGUAJES & RUNTIMES
        "react": BrandSpec("react", "React.js SPA", "FRONTEND", "#61DAFB", "#F0FDFF", "browser", ["React.js", "React"]),
        "nextjs": BrandSpec("nextjs", "Next.js Framework", "FULLSTACK", "#000000", "#F8FAFC", "browser", ["Next.js", "NextJS"]),
        "typescript": BrandSpec("typescript", "TypeScript", "LANGUAGE", "#3178C6", "#EFF6FF", "terminal", ["TypeScript"]),
        "tailwind": BrandSpec("tailwind", "Tailwind CSS", "FRONTEND", "#06B6D4", "#ECFEFF", "browser", ["Tailwind CSS", "Tailwind"]),
        "nodejs": BrandSpec("nodejs", "Node.js V8", "RUNTIME", "#339933", "#F0FDF4", "terminal", ["Node.js", "NodeJS"]),
        "python": BrandSpec("python", "Python ML / FastAPI", "BACKEND_AI", "#3776AB", "#EFF6FF", "python", ["FastAPI", "Pandas", "PyTorch"]),
        "golang": BrandSpec("golang", "Go Lang Microservices", "BACKEND_HIGH_PERF", "#00ADD8", "#F0F9FF", "terminal", ["Golang", "Go Lang", "Goroutines"]),
        "rust": BrandSpec("rust", "Rust Systems Programming", "SYSTEMS", "#DEA584", "#FFF8F5", "terminal", ["Rust"]),
        "fastapi": BrandSpec("fastapi", "FastAPI Framework", "BACKEND_API", "#059669", "#ECFDF5", "api", ["FastAPI", "Pydantic"]),
        "graphql": BrandSpec("graphql", "GraphQL API Gateway", "API_GATEWAY", "#E10098", "#FDF2F8", "api", ["GraphQL"]),
        "grpc": BrandSpec("grpc", "gRPC High-Performance", "RPC_FRAMEWORK", "#244C5A", "#EFF6FF", "api", ["gRPC", "Protobuf"]),
        "nginx": BrandSpec("nginx", "NGINX Reverse Proxy", "PROXY", "#009639", "#F0FDF4", "gateway", ["NGINX"]),
        "envoy": BrandSpec("envoy", "Envoy Service Proxy", "SERVICE_MESH", "#B54D9D", "#FAF5FF", "gateway", ["Envoy", "xDS API"]),

        # 9. AI & LLM PLATFORMS
        "openai": BrandSpec("openai", "OpenAI Platform", "AI_LLM", "#10A37F", "#ECFDF5", "robot", ["GPT-4", "OpenAI", "ChatGPT"]),
        "anthropic": BrandSpec("anthropic", "Anthropic Claude", "AI_LLM", "#D97706", "#FFFBEB", "robot", ["Claude", "Anthropic"]),
        "gemini": BrandSpec("gemini", "Google Gemini AI", "AI_LLM", "#4285F4", "#EFF6FF", "robot", ["Gemini", "Gemini AI"]),
        "ollama": BrandSpec("ollama", "Ollama Local LLM", "AI_LLM", "#18181B", "#F8FAFC", "robot", ["Ollama"]),
        "langchain": BrandSpec("langchain", "LangChain Framework", "AI_ORCHESTRATION", "#000000", "#F8FAFC", "robot", ["LangChain"]),
        "n8n": BrandSpec("n8n", "n8n Workflow Automation", "AUTOMATION", "#EA4B71", "#FFF1F2", "pipeline", ["n8n"]),

        # 10. COMUNICACIÓN, DISEÑO & SAAS
        "slack": BrandSpec("slack", "Slack API", "COMMUNICATION", "#4A154B", "#FAF5FF", "users", ["Slack"]),
        "whatsapp": BrandSpec("whatsapp", "WhatsApp Business API", "MESSAGING", "#25D366", "#F0FDF4", "users", ["WhatsApp"]),
        "figma": BrandSpec("figma", "Figma Design", "DESIGN", "#F24E1E", "#FFF5F2", "browser", ["Figma"]),
        "notion": BrandSpec("notion", "Notion Workspace", "DOCS", "#191919", "#F8FAFC", "file", ["Notion"]),
        "linear": BrandSpec("linear", "Linear Issues", "PRODUCT", "#5E6AD2", "#EEF2FF", "pipeline", ["Linear"]),
        "sap": BrandSpec("sap", "SAP ERP Enterprise", "ERP", "#008FD3", "#EFF8FF", "database", ["SAP"]),
        "shopify": BrandSpec("shopify", "Shopify E-commerce", "ECOMMERCE", "#7AB55C", "#F0FDF4", "card", ["Shopify"])
    }

    @classmethod
    def resolve_brand_icon(cls, brand: BrandSpec) -> str:
        """Devuelve `brand:<id>` cuando existe pack curado offline o está activo `SKETION_REMOTE_ASSETS`."""
        try:
            from render.remote_assets import RemoteAssetResolver
            if RemoteAssetResolver.has_bundled_brand(brand.brand_id) or RemoteAssetResolver.is_remote_enabled():
                return f"brand:{brand.brand_id}"
        except Exception:
            pass
        return brand.vector_icon

    @classmethod
    def match_brand(cls, text: str) -> Optional[BrandSpec]:
        """
        Detecta automáticamente si un texto corresponde a una marca conocida usando
        límites de palabra estrictos para evitar falsos positivos entre subcadenas.
        """
        t_low = text.lower().strip()

        def _word_match(token: str, haystack: str) -> bool:
            tok = token.lower().strip()
            if not tok:
                return False
            return bool(re.search(rf"(?<![\w]){re.escape(tok)}(?![\w])", haystack))

        for brand_key, spec in cls._BRANDS.items():
            # 1. Chequeo por clave de marca (evitar falsos positivos de palabras inglesas en prosa no-tech)
            ambiguous_english = {"aurora", "vault", "slack", "spark", "rust", "neon", "chroma", "helm", "plaid", "sap", "linear", "notion"}
            if _word_match(brand_key, t_low):
                if brand_key in ambiguous_english and not re.search(r"(?<![\w])(?:aws|rds|db|sql|hashicorp|data|cluster|api|erp|apache|k8s|vector|gpu|bot|chat|app|sdk|fintech|banking|code|issue|wiki|docs|workspace)(?![\w])", t_low):
                    continue
                return spec

            # 2. Chequeo por Display Name completo
            if _word_match(spec.display_name, t_low):
                return spec

            # 3. Chequeo por tags técnicos (con límite de palabra completo)
            for tag in spec.tech_tags:
                if _word_match(tag, t_low):
                    return spec

        return None

    @classmethod
    def get_all_brands(cls) -> List[BrandSpec]:
        return list(cls._BRANDS.values())

    @classmethod
    def count(cls) -> int:
        return len(cls._BRANDS)
