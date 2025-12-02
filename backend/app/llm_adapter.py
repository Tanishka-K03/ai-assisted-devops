import os
import asyncio
from openai import OpenAI

OPENAI_KEY = os.getenv("OPENAI_API_KEY")


class LLMAdapter:
    def __init__(self, model="gpt-4o-mini"):
        self.model = model

        if OPENAI_KEY:
            self.client = OpenAI(api_key=OPENAI_KEY)
            self.provider = "openai"
        else:
            self.client = None
            self.provider = "local"

    async def generate(self, prompt: str, max_tokens=600):
        if self.provider == "openai":
            try:
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a DevOps assistant. Generate Kubernetes YAML and explain the reasoning."},
                        {"role": "user", "content": prompt},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.0,
                )

                return completion.choices[0].message["content"]

            except Exception as e:
                return f"ERROR calling OpenAI API: {str(e)}"

        # fallback example
        example = """```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 2
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.23
        resources:
          limits:
            memory: "200Mi"
            cpu: "250m"
---
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  ports:
  - port: 80
    targetPort: 80
  type: ClusterIP
```---EXPLAIN---
Generated a Deployment with 2 replicas and a ClusterIP Service for nginx.
"""
        return example
