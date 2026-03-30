from pydantic import BaseModel


class RecommendedModel(BaseModel):
    name: str
    role: str
    memory_profile: str
    why_it_matters: str


def get_recommended_models() -> list[RecommendedModel]:
    return [
        RecommendedModel(
            name="qwen2.5:3b",
            role="fast baseline",
            memory_profile="Lightweight and realistic for repeated laptop benchmarks.",
            why_it_matters="Good for showing low latency and acceptable local quality.",
        ),
        RecommendedModel(
            name="gemma3:4b",
            role="balanced option",
            memory_profile="Comfortable fit for 24 GB system RAM and modest GPU offload.",
            why_it_matters="Useful middle point between responsiveness and answer quality.",
        ),
        RecommendedModel(
            name="mistral:7b",
            role="quality-first candidate",
            memory_profile="Heavier than the others but still practical in quantized form on this machine.",
            why_it_matters="Shows the latency cost of chasing better quality offline.",
        ),
    ]

