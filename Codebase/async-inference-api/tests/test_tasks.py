"""Unit tests for the job function."""


def test_run_inference_returns_prediction(mock_pipeline):
    from worker.tasks import run_inference

    out = run_inference("hello world")
    assert out["input"] == "hello world"
    assert isinstance(out["prediction"], list)
    assert out["prediction"][0]["label"] == "POSITIVE"
    mock_pipeline.assert_called_once_with("hello world")


def test_run_inference_empty_input_still_runs(mock_pipeline):
    from worker.tasks import run_inference

    out = run_inference("")
    assert out["input"] == ""
    assert isinstance(out["prediction"], list)