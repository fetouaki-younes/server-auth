# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestAuthOAuthFilterByDomain(HttpCase):
    def test_filter_providers_by_domain(self):
        Provider = self.env["auth.oauth.provider"]
        view = Provider.get_view(
            view_id=self.env.ref("auth_oauth.view_oauth_provider_form").id,
            view_type="form",
        )
        self.assertIn("allowed_domains", view["arch"])

        base_vals = {
            "enabled": True,
            "auth_endpoint": "https://oauth.example.com/auth",
            "scope": "openid",
            "validation_endpoint": "https://oauth.example.com/tokeninfo",
        }
        Provider.create(
            {
                **base_vals,
                "name": "Provider Unrestricted",
                "body": "Provider Unrestricted",
                "allowed_domains": False,
            }
        )
        Provider.create(
            {
                **base_vals,
                "name": "Provider Allowed Local",
                "body": "Provider Allowed Local",
                "allowed_domains": "other.example.com, 127.0.0.1",
            }
        )
        Provider.create(
            {
                **base_vals,
                "name": "Provider Blocked Domain",
                "body": "Provider Blocked Domain",
                "allowed_domains": "blocked.example.com",
            }
        )

        response = self.url_open("/web/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Provider Unrestricted", response.text)
        self.assertIn("Provider Allowed Local", response.text)
        self.assertNotIn("Provider Blocked Domain", response.text)
