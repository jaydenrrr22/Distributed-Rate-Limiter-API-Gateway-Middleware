import random
from locust import FastHttpUser, task, between


class RateLimiterUser(FastHttpUser):
    """
    Simulates concurrent traffic across both anonymous IP clients
    and authenticated API-key tiers against the FastAPI rate limiter.
    """
    wait_time = between(0.05, 0.2)

    def on_start(self):
        # Assign each simulated user a distinct client identity
        self.user_id = random.randint(1, 200)
        self.api_key = f"tier-pro-user-{self.user_id % 25}"

    @task(3)
    def hit_anonymous_endpoint(self):
        """Simulates unauthenticated traffic throttled by X-Forwarded-For IP."""
        headers = {"X-Forwarded-For": f"10.0.1.{self.user_id}"}
        with self.client.get(
            "/api/data",
            headers=headers,
            name="/api/data [Anonymous IP]",
            catch_response=True,
        ) as resp:
            if resp.status_code == 200:
                resp.success()
            elif resp.status_code == 429:
                # 429 is expected rate-limiter enforcement; verify Retry-After exists
                if "Retry-After" in resp.headers:
                    resp.success()
                else:
                    resp.failure("429 returned without Retry-After header")
            else:
                resp.failure(f"Unexpected status {resp.status_code}")

    @task(2)
    def hit_authenticated_tier(self):
        """Simulates API-key traffic throttled by tier quota."""
        headers = {"X-API-Key": self.api_key}
        with self.client.get(
            "/api/data",
            headers=headers,
            name="/api/data [API Key Tier]",
            catch_response=True,
        ) as resp:
            if resp.status_code == 200:
                resp.success()
            elif resp.status_code == 429:
                if "Retry-After" in resp.headers:
                    resp.success()
                else:
                    resp.failure("429 returned without Retry-After header")
            else:
                resp.failure(f"Unexpected status {resp.status_code}")