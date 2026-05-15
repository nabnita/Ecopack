"""
EcoPack — Packaging Business Logic Service
Handles optimization scoring and alternatives recommendation.
"""
from typing import Dict, Any, List, Optional
from app.schemas.packaging import (
    MaterialScore,
    OptimizationResponse,
    Alternative,
    AlternativesResponse,
    DimensionsResponse,
)
from app.core.logging import logger

# ─── Material Knowledge Base ──────────────────────────────────────────────────

MATERIALS_DB: Dict[str, Dict[str, Any]] = {
    "Corrugated Cardboard": {
        "base_sustainability": 85,
        "base_protection": 75,
        "base_cost": 90,
        "biodegradable": True,
        "recyclable": True,
        "moisture_resistant": False,
        "weight_capacity": "Medium",
        "fragility_support": "Medium",
        "pros": [
            "Widely recyclable and biodegradable",
            "Extremely cost-effective",
            "Easy to source and customize",
            "Lightweight yet structurally sound",
        ],
        "cons": [
            "Poor moisture resistance",
            "Limited protection for very fragile items",
            "Less premium aesthetic",
        ],
    },
    "Molded Pulp": {
        "base_sustainability": 95,
        "base_protection": 88,
        "base_cost": 70,
        "biodegradable": True,
        "recyclable": True,
        "moisture_resistant": False,
        "weight_capacity": "Medium",
        "fragility_support": "High",
        "pros": [
            "100% compostable and biodegradable",
            "Excellent shock absorption",
            "Made from recycled paper waste",
            "Custom-moldable for product shape",
        ],
        "cons": [
            "Higher production cost than cardboard",
            "Not suitable for wet environments",
            "Longer lead times for custom molds",
        ],
    },
    "Bioplastic": {
        "base_sustainability": 75,
        "base_protection": 80,
        "base_cost": 55,
        "biodegradable": True,
        "recyclable": False,
        "moisture_resistant": True,
        "weight_capacity": "Light",
        "fragility_support": "Medium",
        "pros": [
            "Derived from renewable plant sources",
            "Good moisture barrier properties",
            "Transparent options available",
            "Compostable in industrial facilities",
        ],
        "cons": [
            "Requires industrial composting",
            "Higher cost than conventional plastic",
            "Not recyclable in most streams",
        ],
    },
    "Recycled Plastic": {
        "base_sustainability": 65,
        "base_protection": 85,
        "base_cost": 88,
        "biodegradable": False,
        "recyclable": True,
        "moisture_resistant": True,
        "weight_capacity": "Heavy",
        "fragility_support": "Medium",
        "pros": [
            "Diverts plastic waste from landfills",
            "Excellent moisture and chemical resistance",
            "Durable for heavy-duty applications",
            "Cost-effective at scale",
        ],
        "cons": [
            "Not biodegradable",
            "Quality varies by recycled source",
            "Consumer perception challenges",
        ],
    },
    "Foam Cushioning": {
        "base_sustainability": 25,
        "base_protection": 98,
        "base_cost": 72,
        "biodegradable": False,
        "recyclable": False,
        "moisture_resistant": True,
        "weight_capacity": "Heavy",
        "fragility_support": "High",
        "pros": [
            "Industry-leading shock absorption",
            "Excellent vibration dampening",
            "Moisture and dust resistant",
            "Lightweight relative to protection level",
        ],
        "cons": [
            "Not biodegradable or recyclable",
            "Significant environmental impact",
            "Can off-gas chemicals",
        ],
    },
    "Glass": {
        "base_sustainability": 80,
        "base_protection": 70,
        "base_cost": 40,
        "biodegradable": False,
        "recyclable": True,
        "moisture_resistant": True,
        "weight_capacity": "Light",
        "fragility_support": "Low",
        "pros": [
            "Infinitely recyclable without quality loss",
            "Chemically inert — no leaching",
            "Premium aesthetic and feel",
            "Excellent barrier properties",
        ],
        "cons": [
            "Heavy — increases shipping costs",
            "Fragile — risk of breakage",
            "High energy for manufacturing",
        ],
    },
    "Bamboo": {
        "base_sustainability": 97,
        "base_protection": 82,
        "base_cost": 45,
        "biodegradable": True,
        "recyclable": True,
        "moisture_resistant": False,
        "weight_capacity": "Medium",
        "fragility_support": "Medium",
        "pros": [
            "One of the fastest-growing plants on Earth",
            "No pesticides needed for cultivation",
            "Naturally antimicrobial",
            "Strong and lightweight",
        ],
        "cons": [
            "Higher manufacturing cost",
            "Limited scalability",
            "Requires treatment for moisture resistance",
        ],
    },
    "Hemp Fabric": {
        "base_sustainability": 96,
        "base_protection": 60,
        "base_cost": 38,
        "biodegradable": True,
        "recyclable": True,
        "moisture_resistant": False,
        "weight_capacity": "Light",
        "fragility_support": "Low",
        "pros": [
            "Carbon-negative cultivation",
            "Extremely durable natural fiber",
            "Naturally pest-resistant",
            "Soft and aesthetically appealing",
        ],
        "cons": [
            "Lower structural protection",
            "Limited moisture resistance",
            "Niche supply chain availability",
        ],
    },
}

# Score weights
WEIGHTS = {"sustainability": 0.50, "protection": 0.30, "cost": 0.20}


def _level_to_num(level: str) -> int:
    return {"Low": 0, "Medium": 1, "High": 2}.get(level, 1)


def _compute_adjusted_scores(
    material: str,
    props: Dict[str, Any],
    fragility: str,
    moisture_sensitivity: str,
    eco_priority: str,
    cost_sensitivity: str,
    weight_category: str,
) -> Dict[str, float]:
    """Adjusts base scores based on product requirements."""
    sus = props["base_sustainability"]
    pro = props["base_protection"]
    cost = props["base_cost"]

    # Fragility adjustment — high fragility boosts protection score if material supports it
    if fragility == "High" and props["fragility_support"] == "High":
        pro = min(100, pro + 10)
    elif fragility == "High" and props["fragility_support"] == "Low":
        pro = max(0, pro - 15)

    # Moisture adjustment
    if moisture_sensitivity == "High" and not props["moisture_resistant"]:
        sus = max(0, sus - 10)
        pro = max(0, pro - 12)

    # Eco priority boost
    eco_num = _level_to_num(eco_priority)
    if eco_num == 2:  # High eco priority
        if props["biodegradable"]:
            sus = min(100, sus + 5)
        else:
            sus = max(0, sus - 10)

    # Cost sensitivity
    cost_num = _level_to_num(cost_sensitivity)
    if cost_num == 2 and cost < 50:  # High cost sensitivity, expensive material
        cost = max(0, cost - 10)

    # Weight capacity
    if weight_category == "Heavy" and props["weight_capacity"] != "Heavy":
        pro = max(0, pro - 15)

    return {
        "sustainability": round(sus, 1),
        "protection": round(pro, 1),
        "cost": round(cost, 1),
    }


# ─── Optimization Service ─────────────────────────────────────────────────────

def optimize_packaging(request_data: Dict[str, Any]) -> OptimizationResponse:
    """Scores and ranks all materials based on weighted criteria."""
    fragility = request_data.get("fragility", "Medium")
    moisture = request_data.get("moisture_sensitivity", "Medium")
    eco = request_data.get("eco_priority", "Medium")
    cost = request_data.get("cost_sensitivity", "Medium")
    weight = request_data.get("weight_category", "Medium")

    scored: List[MaterialScore] = []

    for material, props in MATERIALS_DB.items():
        adj = _compute_adjusted_scores(
            material, props, fragility, moisture, eco, cost, weight
        )
        total = round(
            adj["sustainability"] * WEIGHTS["sustainability"]
            + adj["protection"] * WEIGHTS["protection"]
            + adj["cost"] * WEIGHTS["cost"],
            2,
        )
        scored.append(
            MaterialScore(
                material=material,
                sustainability_score=adj["sustainability"],
                protection_score=adj["protection"],
                cost_score=adj["cost"],
                total_score=total,
                rank=0,  # assigned below
            )
        )

    scored.sort(key=lambda x: x.total_score, reverse=True)
    for i, item in enumerate(scored):
        item.rank = i + 1

    return OptimizationResponse(
        success=True,
        ranked_materials=scored,
        weights=WEIGHTS,
        top_recommendation=scored[0].material,
    )


# ─── Alternatives Service ─────────────────────────────────────────────────────

def get_alternatives(request_data: Dict[str, Any]) -> AlternativesResponse:
    """Returns top 3 alternative packaging materials with reasoning."""
    fragility = request_data.get("fragility", "Medium")
    moisture = request_data.get("moisture_sensitivity", "Medium")
    eco = request_data.get("eco_priority", "Medium")
    cost = request_data.get("cost_sensitivity", "Medium")
    weight = request_data.get("weight_category", "Medium")
    current = request_data.get("current_material", "")

    scored: List[Dict[str, Any]] = []

    for material, props in MATERIALS_DB.items():
        if material.lower() == (current or "").lower():
            continue
        adj = _compute_adjusted_scores(
            material, props, fragility, moisture, eco, cost, weight
        )
        total = (
            adj["sustainability"] * WEIGHTS["sustainability"]
            + adj["protection"] * WEIGHTS["protection"]
            + adj["cost"] * WEIGHTS["cost"]
        )
        scored.append({"material": material, "props": props, "adj": adj, "total": total})

    scored.sort(key=lambda x: x["total"], reverse=True)
    top3 = scored[:3]

    alternatives: List[Alternative] = []
    for rank, item in enumerate(top3, start=1):
        m = item["material"]
        props = item["props"]
        adj = item["adj"]
        total = item["total"]

        eco_score = round(adj["sustainability"] / 10, 1)
        cost_index = round((100 - adj["cost"]) / 10, 1)

        fragility_str = props.get("fragility_support", "Medium")
        protection_rating = {"High": "Excellent", "Medium": "Good", "Low": "Basic"}.get(
            fragility_str, "Good"
        )

        reasoning = (
            f"{m} scores {total:.1f}/100 overall. "
            f"Sustainability: {adj['sustainability']}/100, "
            f"Protection: {adj['protection']}/100, "
            f"Cost efficiency: {adj['cost']}/100."
        )
        if props.get("biodegradable"):
            reasoning += " Fully biodegradable."
        if props.get("recyclable"):
            reasoning += " Recyclable at end-of-life."

        alternatives.append(
            Alternative(
                rank=rank,
                material=m,
                eco_score=eco_score,
                cost_index=cost_index,
                protection_rating=protection_rating,
                pros=props.get("pros", []),
                cons=props.get("cons", []),
                reasoning=reasoning,
            )
        )

    summary = (
        f"Based on your requirements (Fragility: {fragility}, "
        f"Eco Priority: {eco}, Cost Sensitivity: {cost}), "
        f"the top alternative is {alternatives[0].material if alternatives else 'N/A'}."
    )

    return AlternativesResponse(
        success=True,
        alternatives=alternatives,
        comparison_summary=summary,
    )


# ─── Dimensions Service ───────────────────────────────────────────────────────

def calculate_dimensions(request_data: Dict[str, Any]) -> DimensionsResponse:
    """Estimates optimal packaging dimensions with padding allowances."""
    pl = float(request_data.get("product_length", 10))
    pw = float(request_data.get("product_width", 10))
    ph = float(request_data.get("product_height", 10))
    weight = float(request_data.get("product_weight", 0.5))
    fragility = request_data.get("fragility", "Medium")

    # Padding lookup (cm per side)
    padding_map = {"Low": 1.5, "Medium": 3.0, "High": 5.0}
    padding = padding_map.get(fragility, 3.0)

    pkg_l = round(pl + 2 * padding, 2)
    pkg_w = round(pw + 2 * padding, 2)
    pkg_h = round(ph + 2 * padding, 2)

    vol_product = round(pl * pw * ph, 2)
    vol_package = round(pkg_l * pkg_w * pkg_h, 2)
    empty_space = round((1 - vol_product / vol_package) * 100, 1)

    # Material saved estimate (vs industry average 40% void fill)
    industry_void = 40.0
    saved = round(max(0, industry_void - empty_space), 1)
    material_saved_str = f"{saved}% less void fill vs industry average"

    # Shipping efficiency: higher = better (penalize oversized)
    base_efficiency = 100 - (empty_space * 0.6)
    weight_penalty = max(0, (weight - 5) * 0.5)
    efficiency = round(max(0, min(100, base_efficiency - weight_penalty)), 1)

    notes_map = {
        "Low": "Standard single-wall corrugated packaging is sufficient.",
        "Medium": "Use double-wall corrugation or foam inserts for medium protection.",
        "High": "Add corner protectors and foam padding. Consider a rigid outer shell.",
    }
    note = notes_map.get(fragility, "Apply appropriate padding for product safety.")

    return DimensionsResponse(
        success=True,
        package_length=pkg_l,
        package_width=pkg_w,
        package_height=pkg_h,
        padding_thickness=padding,
        empty_space_percentage=empty_space,
        material_saved_estimate=material_saved_str,
        shipping_efficiency_score=efficiency,
        volume_product=vol_product,
        volume_package=vol_package,
        recommendation_note=note,
    )
