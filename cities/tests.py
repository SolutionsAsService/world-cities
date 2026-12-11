from django.test import SimpleTestCase
from . import services as S

class SiteTests(SimpleTestCase):
    def test_pages_render(self):
        for url in ["/", "/browse", "/atlas", "/names", "/about", "/404", "/data/cities.json", "/data/world-cities.csv"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
    def test_unknown_url_is_404(self):
        self.assertEqual(self.client.get("/nope").status_code, 404)
    def test_home_figures_come_from_the_csv(self):
        html = self.client.get("/").content.decode()
        self.assertIn(f"{S.N:,} cities.", html); self.assertIn(f"{S.n_countries} countries.", html)
    def test_every_country_has_a_continent(self):
        self.assertTrue(set(S.by_country) <= set(S.CONTINENT_OF))
