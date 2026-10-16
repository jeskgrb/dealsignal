"""Integration checks for running the extracted project independently."""
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class DashboardTests(unittest.TestCase):
    def run_app(self):
        app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=60).run()
        self.assertFalse(list(app.exception), [error.value for error in app.exception])
        return app

    def test_dashboard_and_filters(self):
        app = self.run_app()
        data = pd.read_csv(ROOT / 'data/results.csv')
        totals = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(int(totals['Deals Totais']), len(data))
        office = sorted(data['office'].dropna().unique())[0]
        app.selectbox(key='sel_office').select(office).run()
        self.assertFalse(list(app.exception))
        totals = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(int(totals['Deals Totais']), int((data.office == office).sum()))

    def test_selected_deal_without_ai_key(self):
        with patch.dict('os.environ', {'GROQ_API_KEY': ''}), patch('groq.Groq') as groq:
            app = self.run_app()
            data = pd.read_csv(ROOT / 'data/results.csv')
            app.session_state['selected_deal_id'] = data.iloc[0]['opportunity_id']
            app.run()
            self.assertFalse(list(app.exception), [error.value for error in app.exception])
            self.assertTrue(app.session_state['selected_deal_id'])
            groq.assert_not_called()

    def test_search_accepts_literal_characters_and_no_results(self):
        app = self.run_app()
        app.text_input(key='_pipeline_search').set_value('[').run()
        self.assertFalse(list(app.exception), [error.value for error in app.exception])
        app.text_input(key='_pipeline_search').set_value('no-matching-deal-987654321').run()
        self.assertFalse(list(app.exception))
        self.assertTrue(app.dataframe[0].value.empty)

    def test_exports(self):
        from utils.report import generate_csv, generate_pdf
        data = pd.read_csv(ROOT / 'data/results.csv').head(10)
        metadata = json.loads((ROOT / 'model/artifacts/metadata.json').read_text())
        csv = generate_csv(data)
        self.assertIn(b'Rating', csv)
        self.assertEqual(len(pd.read_csv(__import__('io').BytesIO(csv))), 10)
        pdf = generate_pdf(data, {'Deals Totais': str(len(data))}, {}, metadata)
        self.assertTrue(pdf.startswith(b'%PDF-'))
        self.assertIn(b'%%EOF', pdf[-32:])


@unittest.skipUnless(importlib.util.find_spec('fastapi'), 'Install requirements-full.txt for API checks')
class ApiTests(unittest.TestCase):
    def test_artifacts_health_score_and_email_preview(self):
        from fastapi.testclient import TestClient
        from api import app
        with patch('smtplib.SMTP') as smtp, TestClient(app) as client:
            health = client.get('/health')
            self.assertEqual(health.status_code, 200)
            result = client.post('/score', json={
                'sales_agent': 'Diego Ferreira',
                'product': 'Finance Management',
                'effective_value': 25000,
                'engage_date': '2026-10-01',
                'deal_stage': 'Engaging',
            })
            self.assertEqual(result.status_code, 200, result.text)
            score = result.json()
            self.assertGreaterEqual(score['win_probability'], 0)
            self.assertLessEqual(score['win_probability'], 1)
            self.assertAlmostEqual(score['expected_revenue'], score['win_probability'] * 25000, delta=5)
            preview = client.post('/notify-email/preview', json={'deals': [{
                'account_name': 'Conta de teste', 'final_score': 42,
                'rating': 'C', 'friction': 'high', 'win_probability': 0.42,
                'days_in_stage': 28, 'next_action': 'Mapear decisor',
            }]})
            self.assertEqual(preview.status_code, 200, preview.text)
            self.assertIn('Conta de teste', preview.text)
            smtp.assert_not_called()


if __name__ == '__main__':
    unittest.main()
