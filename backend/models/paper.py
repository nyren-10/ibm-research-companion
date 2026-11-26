"""Paper data models representing live academic literature records."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl


class YearCitationCount(BaseModel):
    """Publication/citation count for a single year."""
    year: int
    cited_by_count: int = 0


class Paper(BaseModel):
    """
    Canonical Paper model - Single Source of Truth for paper identity.
    Only papers originating from verified live academic APIs may instantiate this.
    """
    id: str = Field(..., description="Unique internal paper ID, e.g. 'openalex:W123' or 'arxiv:2301.00001'")
    doi: Optional[str] = Field(default=None, description="Cleaned Digital Object Identifier (e.g. '10.1145/...')")
    arxiv_id: Optional[str] = Field(default=None, description="Normalized arXiv ID without version, e.g. '2301.00001'")
    openalex_id: Optional[str] = Field(default=None, description="OpenAlex ID, e.g. 'W4285719001'")
    title: str = Field(..., min_length=1, description="Paper title")
    authors: List[str] = Field(default_factory=list, description="List of author display names")
    year: Optional[int] = Field(default=None, description="Publication year")
    venue: Optional[str] = Field(default=None, description="Journal or conference venue")
    abstract: Optional[str] = Field(default=None, description="Abstract text")
    cited_by_count: int = Field(default=0, ge=0, description="Total citation count")
    referenced_works: List[str] = Field(default_factory=list, description="IDs of referenced works")
    concepts: List[str] = Field(default_factory=list, description="OpenAlex concepts or categories")
    topics: List[str] = Field(default_factory=list, description="Granular research topics")
    counts_by_year: List[YearCitationCount] = Field(default_factory=list, description="Historical yearly citation counts")
    url: Optional[str] = Field(default=None, description="Primary landing page or PDF URL")
    source_apis: List[str] = Field(default_factory=list, description="List of source APIs, e.g. ['openalex', 'arxiv']")
    extra_metadata: Dict[str, Any] = Field(default_factory=dict, description="Extensible metadata from source APIs")
