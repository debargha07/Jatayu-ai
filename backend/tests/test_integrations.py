import pytest
import asyncio
from app.integrations.openalex import OpenAlexClient
from app.integrations.arxiv import ArxivClient
from app.integrations.crossref import CrossrefClient

@pytest.mark.asyncio
async def test_openalex_search():
    client = OpenAlexClient()
    results = await client.search_works("EEG driver fatigue detection", limit=3)
    assert isinstance(results, list)
    if results:
        paper = results[0]
        assert "title" in paper
        assert "primary_source" in paper
        assert paper["primary_source"] == "OpenAlex"
        print(f"\n[OpenAlex Success] Title: {paper['title']}, Year: {paper.get('publication_year')}")

@pytest.mark.asyncio
async def test_arxiv_search():
    client = ArxivClient()
    results = await client.search("EEG driver fatigue deep learning", limit=3)
    assert isinstance(results, list)
    if results:
        paper = results[0]
        assert "title" in paper
        assert paper["primary_source"] == "arXiv"
        print(f"\n[arXiv Success] Title: {paper['title']}, PDF: {paper.get('pdf_url')}")

@pytest.mark.asyncio
async def test_crossref_search():
    client = CrossrefClient()
    results = await client.search("EEG driver fatigue", limit=3)
    assert isinstance(results, list)
    if results:
        paper = results[0]
        assert "title" in paper
        assert paper["primary_source"] == "Crossref"
        print(f"\n[Crossref Success] Title: {paper['title']}, DOI: {paper.get('doi')}")

if __name__ == "__main__":
    asyncio.run(test_openalex_search())
    asyncio.run(test_arxiv_search())
    asyncio.run(test_crossref_search())
    print("\nAll integration checks passed successfully!")

