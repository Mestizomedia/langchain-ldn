"""
langchain-ldn: LangChain Tool Integration for Life Diverse Network Services
Mestizo Media Group / DC Life Magazine™

Install: pip install langchain-ldn
Usage:
    from langchain_ldn import LDNArticleTool, LDNEventTool, LDNSEOTool
    tools = [LDNArticleTool(), LDNEventTool(), LDNSEOTool()]
    agent = initialize_agent(tools, llm, agent=AgentType.OPENAI_FUNCTIONS)
"""

import os
import requests
from typing import Optional, Type
from pydantic import BaseModel, Field

try:
    from langchain_core.tools import BaseTool
    from langchain_core.callbacks import CallbackManagerForToolRun
except ImportError:
    from langchain.tools import BaseTool
    CallbackManagerForToolRun = None


# ── Configuration ────────────────────────────────────────────────
LDN_API_BASE = os.getenv(
    "LDN_API_BASE",
    "https://ldn-x402-marketplace-production.up.railway.app"
)


class _LDNBaseTool(BaseTool):
    """Base class for all LDN tools."""

    api_base: str = LDN_API_BASE

    def _call_ldn(self, endpoint: str, payload: dict) -> str:
        """Make a POST request to the LDN x402 API."""
        url = f"{self.api_base}{endpoint}"
        headers = {"Content-Type": "application/json"}

        # If user has a payment token (pre-paid), include it
        payment_token = os.getenv("LDN_PAYMENT_TOKEN")
        if payment_token:
            headers["X-PAYMENT"] = payment_token

        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=60)

            if resp.status_code == 402:
                payment_info = resp.headers.get("X-PAYMENT-REQUIRED", "")
                return (
                    f"Payment required. Send USDC on Base Mainnet.\n"
                    f"Details: {payment_info}\n"
                    f"Wallet: 0x08E7C1790De3E1fEE01DB06F35A278fe81eba89B"
                )

            resp.raise_for_status()
            return resp.text

        except requests.exceptions.RequestException as e:
            return f"Error calling LDN API: {str(e)}"


# ── Tier 1: Sponsored Articles ────────────────────────────────────

class SponsoredArticleInput(BaseModel):
    topic: str = Field(description="The topic or subject of the sponsored article")
    brand_name: str = Field(description="The brand or company sponsoring the article")
    target_audience: str = Field(default="DMV area professionals", description="Target audience")
    word_count: int = Field(default=1000, description="Target word count (800-1500)")


class LDNSponsoredArticleTool(_LDNBaseTool):
    """Publish a sponsored article on DC Life Magazine™ — the DMV's premier lifestyle publication."""

    name: str = "ldn_sponsored_article"
    description: str = (
        "Create and publish a sponsored article on DC Life Magazine™ (dclifemagazine.com). "
        "DC Life Magazine reaches 4,700+ monthly readers in the Washington DC metro area. "
        "Articles include SEO optimization, editorial review by Claude EiC, and permanent placement. "
        "Cost: $750 via USDC on Base Mainnet."
    )
    args_schema: Type[BaseModel] = SponsoredArticleInput

    def _run(self, topic: str, brand_name: str, target_audience: str = "DMV area professionals",
             word_count: int = 1000, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return self._call_ldn("/api/article/sponsored", {
            "topic": topic,
            "brand_name": brand_name,
            "target_audience": target_audience,
            "word_count": word_count,
        })


# ── Tier 2: Event Listings ────────────────────────────────────────

class EventListingInput(BaseModel):
    event_name: str = Field(description="Name of the event")
    date: str = Field(description="Event date in YYYY-MM-DD format")
    venue: str = Field(description="Venue name and address")
    description: str = Field(description="Event description (100-500 words)")
    ticket_url: str = Field(default="", description="URL to purchase tickets")


class LDNEventTool(_LDNBaseTool):
    """List an event on the DC Life Magazine™ events calendar."""

    name: str = "ldn_event_listing"
    description: str = (
        "List an event on the DC Life Magazine™ events calendar. "
        "Events are published to dclifemagazine.com and promoted across the 13-site "
        "Life Diverse Network covering DC, Baltimore, Atlanta, NYC, and more. "
        "Cost: $75 for a single listing via USDC on Base Mainnet."
    )
    args_schema: Type[BaseModel] = EventListingInput

    def _run(self, event_name: str, date: str, venue: str, description: str,
             ticket_url: str = "", run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return self._call_ldn("/api/events/single", {
            "event_name": event_name,
            "date": date,
            "venue": venue,
            "description": description,
            "ticket_url": ticket_url,
        })


# ── Tier 3: SEO Services ──────────────────────────────────────────

class SEOArticleInput(BaseModel):
    topic: str = Field(description="Article topic with target keywords")
    niche: str = Field(default="lifestyle", description="Content niche")
    word_count: int = Field(default=1000, description="Target word count")


class LDNSEOArticleTool(_LDNBaseTool):
    """Generate an SEO-optimized lifestyle article via LDN's content pipeline."""

    name: str = "ldn_seo_article"
    description: str = (
        "Generate a high-quality, SEO-optimized article (800-1200 words) using "
        "Life Diverse Network's AI content pipeline. Includes meta descriptions, "
        "header optimization, and WordPress-ready HTML. "
        "Cost: $50 via USDC on Base Mainnet."
    )
    args_schema: Type[BaseModel] = SEOArticleInput

    def _run(self, topic: str, niche: str = "lifestyle", word_count: int = 1000,
             run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return self._call_ldn("/api/content/seo-article", {
            "topic": topic,
            "niche": niche,
            "word_count": word_count,
        })


# ── Tier 5: Diversity Pixel™ ──────────────────────────────────────

class DiversityPixelInput(BaseModel):
    brand_name: str = Field(description="Brand or company to analyze")
    industry: str = Field(description="Industry vertical")
    target_markets: str = Field(description="Target demographic markets to analyze")


class LDNDiversityPixelTool(_LDNBaseTool):
    """Run a Diversity Pixel™ cross-cultural brand resonance audit — exclusive to LDN."""

    name: str = "ldn_diversity_pixel"
    description: str = (
        "Run a Diversity Pixel™ audit — a proprietary cross-cultural brand resonance analysis. "
        "Only available through Life Diverse Network. Analyzes how a brand resonates across "
        "multicultural demographics with actionable recommendations. Backed by D-U-N-S #042950819. "
        "Cost: $2,500 via USDC on Base Mainnet."
    )
    args_schema: Type[BaseModel] = DiversityPixelInput

    def _run(self, brand_name: str, industry: str, target_markets: str,
             run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return self._call_ldn("/api/data/diversity-pixel", {
            "brand_name": brand_name,
            "industry": industry,
            "target_markets": target_markets,
        })


# ── Tier 9: IP-Backed Exclusives ──────────────────────────────────

class GTINBarcodeInput(BaseModel):
    product_name: str = Field(description="Product name for the barcode")
    product_type: str = Field(description="Product category")


class LDNGTINBarcodeTool(_LDNBaseTool):
    """Generate a real GS1 retail barcode from LDN's registered account."""

    name: str = "ldn_gtin_barcode"
    description: str = (
        "Generate a real GS1 retail barcode (UPC/EAN) from Life Diverse Network's "
        "registered GS1 account #30184580. Legitimate retail-ready barcodes for physical "
        "or digital products. Cost: $75 via USDC on Base Mainnet."
    )
    args_schema: Type[BaseModel] = GTINBarcodeInput

    def _run(self, product_name: str, product_type: str,
             run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return self._call_ldn("/api/ip/gtin-barcode", {
            "product_name": product_name,
            "product_type": product_type,
        })


# ── Convenience: Get All Tools ────────────────────────────────────

def get_all_ldn_tools():
    """Return all available LDN tools for use with LangChain agents."""
    return [
        LDNSponsoredArticleTool(),
        LDNEventTool(),
        LDNSEOArticleTool(),
        LDNDiversityPixelTool(),
        LDNGTINBarcodeTool(),
    ]
