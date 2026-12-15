"""Tests for reconciled advanced system modules under projects/."""

from __future__ import annotations

import importlib.util
import os
import random
import pytest


def _load(rel_path: str, module_name: str):
    full = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", rel_path))
    spec = importlib.util.spec_from_file_location(module_name, full)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


vector_mod = _load("projects/vector-index/index.py", "adv_vector_index")
drift_mod = _load("projects/mlops-drift/drift.py", "adv_mlops_drift")
gateway_mod = _load("projects/webhook-gateway/gateway.py", "adv_webhook_gateway")
qnoise_mod = _load("projects/quantum-noise/noise.py", "adv_quantum_noise")
telemetry_mod = _load("projects/telemetry-anomaly/anomaly.py", "adv_telemetry_anomaly")
logistic_mod = _load("projects/ml-from-scratch/logistic.py", "adv_ml_logistic")
nn_mod = _load("projects/neural-network-scratch/nn.py", "adv_nn_scratch")
attention_mod = _load("projects/attention-from-scratch/attention.py", "adv_attention_scratch")
appsec_mod = _load("projects/appsec-scanner/scanner.py", "adv_appsec_scanner")


def test_vector_index_exact_quantized_and_recall():
    assert vector_mod.cosine([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
    assert vector_mod.cosine([0.0, 0.0], [1.0, 0.0]) == 0.0
    with pytest.raises(ValueError):
        vector_mod.cosine([1.0], [1.0, 2.0])

    vectors = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.9, 0.1, 0.0]]
    assert vector_mod.search(vectors, [1.0, 0.0, 0.0], k=2) == [0, 2]
    assert vector_mod.search(vectors, [1.0, 0.0, 0.0], k=0) == []

    codes, scale = vector_mod.quantize([0.0, 12.7, -6.35])
    assert codes == [0, 127, -64] or codes == [0, 127, -63]
    deq = vector_mod.dequantize(codes, scale)
    assert deq[1] == pytest.approx(12.7, rel=1e-2)

    qidx = vector_mod.QuantizedIndex(vectors)
    assert qidx.dim == 3
    assert qidx.memory_bytes() < len(vectors) * 3 * 8
    assert qidx.search([1.0, 0.0, 0.0], k=2) == [0, 2]

    bench = vector_mod.benchmark(n=100, dim=16, queries=5, k=5, seed=1)
    assert bench["vectors"] == 100
    assert bench["recall_at_k"] >= 0.8
    assert bench["quantized_bytes"] < bench["float64_bytes"]


def test_mlops_drift_psi_ks_ece_and_rollback():
    rng = random.Random(1)
    base = [rng.gauss(0, 1) for _ in range(500)]
    stable = [rng.gauss(0, 1) for _ in range(500)]
    shifted = [rng.gauss(2.0, 1) for _ in range(500)]

    rep_pass = drift_mod.drift_report(
        base,
        stable,
        probabilities=[0.01, 0.02, 0.98, 0.99],
        labels=[0, 0, 1, 1],
    )
    assert rep_pass["decision"] == "pass"
    assert rep_pass["psi"] <= 0.1
    assert rep_pass["ks"] <= 0.1
    assert rep_pass["ece"] <= 0.05

    rep_rollback = drift_mod.drift_report(base, shifted)
    assert rep_rollback["decision"] == "rollback"
    assert rep_rollback["psi"] > 0.2 or rep_rollback["ks"] > 0.2

    ece_bad = drift_mod.expected_calibration_error([0.95, 0.95, 0.95], [0, 0, 0])
    assert ece_bad == pytest.approx(0.95)
    assert drift_mod.drift_report(base, stable, [0.95, 0.95], [0, 0])["decision"] == "rollback"

    with pytest.raises(ValueError):
        drift_mod.psi([], base)
    with pytest.raises(ValueError):
        drift_mod.ks_statistic(base, [])
    with pytest.raises(ValueError):
        drift_mod.expected_calibration_error([0.5], [1, 0])


def test_webhook_gateway_hmac_replay_and_rbac():
    secret = "whsec_test_key"
    body = '{"event":"deploy"}'
    now = 1_700_000_000
    sig = gateway_mod.sign(secret, body, now)

    assert gateway_mod.verify(secret, body, now, sig, window=300, now=now + 10) is True
    assert gateway_mod.verify(secret, "tampered", now, sig, window=300, now=now + 10) is False
    assert gateway_mod.verify(secret, body, now - 400, sig, window=300, now=now) is False

    cache = gateway_mod.ReplayCache(window=300, max_entries=2)
    assert gateway_mod.verify_delivery(secret, body, now, sig, "d1", cache, now=now) == (True, "ok")
    assert gateway_mod.verify_delivery(secret, body, now, sig, "d1", cache, now=now) == (False, "replay")
    assert gateway_mod.verify_delivery(secret, "bad", now, sig, "d2", cache, now=now) == (False, "bad_signature")
    assert gateway_mod.verify_delivery(secret, body, now - 500, sig, "d3", cache, now=now) == (False, "stale_timestamp")

    # Eviction at max_entries=2
    assert cache.check_and_add("d2", now=now + 1) is True
    assert cache.check_and_add("d3", now=now + 2) is True
    assert "d1" not in cache.seen

    assert gateway_mod.allowed("viewer", "read") is True
    assert gateway_mod.allowed("viewer", "write") is False
    assert gateway_mod.allowed("operator", "write") is True
    assert gateway_mod.allowed("admin", "admin") is True
    assert gateway_mod.allowed("unknown", "read") is False


def test_quantum_noise_channels_and_benchmark():
    p_zero = qnoise_mod.ry_probabilities(0.0)
    assert p_zero[0] == pytest.approx(1.0)
    assert p_zero[1] == pytest.approx(0.0)
    assert qnoise_mod.expectation_z(p_zero) == 1.0

    dep_full = qnoise_mod.depolarizing((1.0, 0.0), 1.0)
    assert dep_full == pytest.approx((0.5, 0.5))
    assert qnoise_mod.expectation_z(dep_full) == 0.0

    bf = qnoise_mod.bit_flip((1.0, 0.0), 0.2)
    assert bf == pytest.approx((0.8, 0.2))
    assert qnoise_mod.expectation_z(bf) == pytest.approx(0.6)

    assert qnoise_mod.noisy_expectation(1.0, 0.1) == 0.9

    rows = qnoise_mod.benchmark(theta=0.7, rates=(0.0, 0.1))
    assert len(rows) == 2
    assert rows[0]["ideal_z"] == rows[0]["depolarizing_z"] == rows[0]["bit_flip_z"]
    assert abs(rows[1]["depolarizing_z"]) < abs(rows[1]["ideal_z"])

    with pytest.raises(ValueError):
        qnoise_mod.depolarizing((0.7, 0.7), 0.1)
    with pytest.raises(ValueError):
        qnoise_mod.bit_flip((1.0, 0.0), 1.5)


def test_telemetry_anomaly_detector_ring_buffer_and_percentiles():
    det = telemetry_mod.Detector(alpha=0.3, warmup=5, threshold=3.0)
    results = [det.update(x) for x in [10, 10, 11, 10, 10, 11, 10, 50]]
    assert results[:7] == [False] * 7
    assert results[7] is True

    with pytest.raises(ValueError):
        telemetry_mod.Detector(alpha=0.0)

    buf = telemetry_mod.RingBuffer(capacity=3)
    for val in (10, 20, 30, 40, 50):
        buf.push(val)
    assert list(buf.values) == [30, 40, 50]
    assert buf.dropped == 2

    assert telemetry_mod.percentile([10, 20, 30, 40], 50) == 20
    assert telemetry_mod.percentile([10, 20, 30, 40], 99) == 40
    with pytest.raises(ValueError):
        telemetry_mod.percentile([], 50)

    bench = telemetry_mod.benchmark(n=2000)
    assert bench["samples"] == 2000
    assert bench["buffered"] == 1000
    assert bench["dropped"] == 1000
    assert bench["throughput_per_sec"] > 0


def test_ml_from_scratch_logistic_regression():
    assert logistic_mod.sigmoid(0.0) == pytest.approx(0.5)
    X = [[0, 0], [0, 1], [1, 0], [1, 1], [2, 2], [3, 3]]
    y = [0, 0, 0, 1, 1, 1]
    model = logistic_mod.LogisticRegression(lr=0.2, epochs=1000).fit(X, y)
    assert model.predict(X) == y


def test_neural_network_scratch_xor():
    assert nn_mod.predict([0, 0]) < 0.2
    assert nn_mod.predict([0, 1]) > 0.8
    assert nn_mod.predict([1, 0]) > 0.8
    assert nn_mod.predict([1, 1]) < 0.2


def test_attention_from_scratch():
    assert attention_mod.softmax([0.0, 0.0]) == pytest.approx([0.5, 0.5])
    Q = [[1.0, 0.0], [0.0, 1.0]]
    K = [[1.0, 0.0], [0.0, 1.0]]
    V = [[10.0, 0.0], [0.0, 20.0]]
    out = attention_mod.attention(Q, K, V)
    assert len(out) == 2 and len(out[0]) == 2
    assert out[0][0] > out[0][1]
    assert out[1][1] > out[1][0]


def test_appsec_scanner_rules(tmp_path):
    vuln = tmp_path / "sample.py"
    vuln.write_text(
        'import hashlib, os\n'
        'api_key = "demo_key_1234"\n'
        'os.system("echo hi")\n'
        'hashlib.md5(b"abc")\n'
        'eval("1+1")\n',
        encoding="utf-8",
    )
    findings = appsec_mod.scan(str(tmp_path))
    rules = {f["rule"] for f in findings}
    assert rules == {"hardcoded-secret", "shell-exec", "weak-hash", "eval-use"}

    clean_dir = tmp_path / "clean"
    clean_dir.mkdir()
    (clean_dir / "ok.py").write_text("import hashlib\nhashlib.sha256(b'ok')\n", encoding="utf-8")
    assert appsec_mod.scan(str(clean_dir)) == []
