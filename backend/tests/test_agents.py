import pytest
from app.agents.planner import ResearchPlannerAgent
from app.agents.ranking import PaperRankingAgent
from app.agents.gap_detector import ResearchGapDetectorAgent
from app.agents.opportunity_gen import ResearchOpportunityGeneratorAgent

@pytest.mark.asyncio
async def test_planner_agent():
    agent = ResearchPlannerAgent()
    context = {
        "topic": "EEG-based driver fatigue detection using deep learning",
        "domain": "Computer Science & AI",
        "research_question": "How to achieve subject-independent accuracy?",
        "keywords": ["EEG", "driver fatigue", "deep learning"]
    }
    res = await agent.execute("test-proj", context)
    assert res["status"] == "success"
    assert "plan" in res
    plan = res["plan"]
    assert "search_queries" in plan
    assert len(plan["search_queries"]) >= 1

@pytest.mark.asyncio
async def test_ranking_agent():
    agent = PaperRankingAgent()
    raw_papers = [
        {
            "doi": "10.1016/j.bspc.2023.104567",
            "title": "Deep learning for EEG driver drowsiness detection",
            "abstract": "We evaluate CNN and LSTM architectures on public benchmark data.",
            "publication_year": 2023,
            "citation_count": 45,
            "is_open_access": True
        },
        {
            "doi": "10.1016/j.bspc.2023.104567", # duplicate DOI
            "title": "Deep learning for EEG driver drowsiness detection (duplicate)",
            "abstract": "We evaluate CNN and LSTM...",
            "publication_year": 2023,
            "citation_count": 45,
            "is_open_access": True
        },
        {
            "doi": "10.1109/TBME.2020.123456",
            "title": "Foundational Survey of Biosignal Processing",
            "abstract": "Comprehensive survey of physiological monitoring.",
            "publication_year": 2020,
            "citation_count": 120,
            "is_open_access": False
        }
    ]
    context = {
        "raw_papers": raw_papers,
        "topic": "EEG driver drowsiness detection",
        "scope": {"max_papers": 10, "min_relevance_score": 0.4}
    }
    res = await agent.execute("test-proj", context)
    assert res["status"] == "success"
    # Deduplication check: 3 papers with 1 duplicate DOI -> 2 unique papers
    assert res["deduplicated_count"] == 2
    assert len(res["papers"]) == 2
    assert res["papers"][0]["relevance_score"] > 0.5

@pytest.mark.asyncio
async def test_gap_detector_agent():
    agent = ResearchGapDetectorAgent()
    context = {
        "topic": "EEG-based driver fatigue detection",
        "papers": [
            {
                "title": "Spatial-Temporal Attention Network for EEG Fatigue Detection",
                "analysis": {
                    "limitations": ["Degrades on unseen subject cohorts without calibration."],
                    "future_work": ["Zero-shot cross-subject transfer learning."]
                }
            }
        ]
    }
    res = await agent.execute("test-proj", context)
    print("Gap detector result keys:", res.keys())
    print("Gaps count:", len(res.get("gaps", [])))
    assert res["status"] == "success"
    assert "gaps" in res
    assert len(res["gaps"]) >= 1
    assert "category" in res["gaps"][0]

@pytest.mark.asyncio
async def test_opportunity_generator_agent():
    agent = ResearchOpportunityGeneratorAgent()
    context = {
        "topic": "EEG driver fatigue",
        "gaps": [{"id": "gap-1", "title": "Cross-Subject Generalization Deficit", "category": "D. Generalization gaps"}],
        "scope": {"computational_resources": "single_gpu", "time_available_months": 6}
    }
    res = await agent.execute("test-proj", context)
    assert res["status"] == "success"
    assert "opportunities" in res
    assert len(res["opportunities"]) == 3 # beginner, intermediate, advanced



if __name__ == "__main__":
    import asyncio
    print("Testing planner agent...")
    asyncio.run(test_planner_agent())
    print("Testing ranking agent...")
    asyncio.run(test_ranking_agent())
    print("Testing gap detector agent...")
    asyncio.run(test_gap_detector_agent())
    print("Testing opportunity generator agent...")
    asyncio.run(test_opportunity_generator_agent())
    print("All agent tests passed!")
