import yaml

class Executor:
    def __init__(self, dry_run=True):
        # dry_run does nothing on Windows, but we keep it for compatibility
        self.dry_run = dry_run

    def validate_k8s_yaml(self, yaml_str):
        """
        Windows-safe validation:
        - No kubectl needed
        - Checks YAML syntax only
        - Prevents WinError 2 (missing kubectl)
        """
        try:
            # Parse all YAML documents
            list(yaml.safe_load_all(yaml_str))

            return True, ["YAML loaded successfully (syntax OK)."]
        except Exception as e:
            return False, [f"YAML parsing error: {str(e)}"]

    def apply_k8s_yaml(self, yaml_str):
        """
        Stub apply function:
        - Real Kubernetes apply requires kubectl + cluster
        - In dev mode we return a safe message
        """
        if self.dry_run:
            return {
                "status": "dry_run_only",
                "message": "Dry-run mode: Kubernetes apply skipped (Windows environment)."
            }

        # If user disables dry_run (not recommended)
        return {
            "status": "not_supported",
            "message": "Real apply not supported without kubectl."
        }
