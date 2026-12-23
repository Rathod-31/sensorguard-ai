"""Run against the real committed model artifacts, not production services."""
import io
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from pypdf import PdfReader
import main
from utils import build_feature_row, top_risk_factors

SAFE = dict(air_temperature=298, process_temperature=308, rotational_speed=1500,
            torque=35, tool_wear=50, machine_type="H")
HIGH = dict(air_temperature=301.7, process_temperature=310.9, rotational_speed=1405,
            torque=46.4, tool_wear=207, machine_type="L")

class TestSensorGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = TestClient(main.app)
        cls.client = cls.ctx.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.ctx.__exit__(None, None, None)

    def test_root_and_readiness(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.head('/').status_code, 200)
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['dataset_rows'], 10000)
        self.assertTrue(response.json()['demo_mode'])
        with patch.object(main, 'bundle', None):
            self.assertEqual(self.client.get('/api/health').status_code, 503)

    def test_invalid_input(self):
        self.assertEqual(self.client.post('/api/predict', json={**SAFE, 'machine_type':'bad'}).status_code, 422)
        self.assertEqual(self.client.post('/api/predict', json={**SAFE, 'torque':-1}).status_code, 422)

    def test_real_predictions(self):
        samples = []
        for payload in (SAFE, HIGH):
            r = self.client.post('/api/predict', json=payload)
            self.assertEqual(r.status_code, 200, r.text)
            result = r.json()
            self.assertTrue(0 <= result['failure_probability'] <= 1)
            self.assertTrue(0 <= result['health_score'] <= 100)
            self.assertIn(result['risk_level'], ('HEALTHY', 'WARNING', 'CRITICAL'))
            self.assertIsNone(result['estimated_failure_hours'])
            self.assertIn('snapshot', result['prediction_scope'])
            samples.append(result)
        self.assertLess(samples[0]['failure_probability'], samples[1]['failure_probability'])

    def test_fleet_counts(self):
        response = self.client.get('/api/dashboard'); self.assertEqual(response.status_code, 200)
        data = response.json(); summary = data['summary']; machines = data['machines']
        self.assertEqual(len(machines), 48)
        self.assertEqual(summary['total_machines'], len(machines))
        self.assertEqual(summary['critical_alerts'] + summary['warning_count'] + summary['healthy_count'], len(machines))
        self.assertEqual(summary['anomalies_today'], sum(m['is_anomaly'] for m in machines))
        self.assertTrue(data['demo_mode'])

    def test_synthetic_anomaly_filters(self):
        all_rows = self.client.get('/api/anomalies?limit=100').json()
        critical = self.client.get('/api/anomalies?severity=CRITICAL&limit=100').json()
        self.assertEqual(len(all_rows), 52)
        self.assertEqual(critical, [r for r in all_rows if r['severity']=='CRITICAL'])
        self.assertTrue(all(r['demo_mode'] for r in all_rows))
        self.assertEqual(self.client.get('/api/anomalies?severity=INVALID').status_code, 422)

    def test_full_pdf(self):
        response = self.client.get('/api/report'); self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['content-type'], 'application/pdf')
        pdf = PdfReader(io.BytesIO(response.content))
        text = '\n'.join(p.extract_text() or '' for p in pdf.pages)
        self.assertIn('Demo Fleet Report', text)
        for machine in self.client.get('/api/dashboard').json()['machines']:
            self.assertIn(machine['id'], text)

    def test_normal_and_anomaly_factors(self):
        _, row = build_feature_row(**SAFE)
        self.assertEqual(top_risk_factors(row.iloc[0], .003), ['Sensor profile within expected variance'])
        self.assertIn('Isolation Forest', top_risk_factors(row.iloc[0], .003, True)[0])

if __name__ == '__main__':
    unittest.main()
