from local_slm_lab.services.model_registry import get_recommended_models


def test_recommended_models_present() -> None:
    models = get_recommended_models()

    assert len(models) == 3
    assert {model.name for model in models} == {"qwen2.5:3b", "gemma3:4b", "mistral:7b"}
