import re
import json

# -----------------------------
# Sample FNOL Input (You can replace with PDF/TXT input later)
# -----------------------------
fnol_text = """
Policy Number: POL123456
Policyholder Name: Ramesh Kumar
Effective Dates: 01-01-2024 to 01-01-2025

Incident Date: 15-03-2025
Time: 10:30 AM
Location: Bangalore
Description: Minor accident, no fraud suspected

Claimant: Ramesh Kumar
Third Parties: None
Contact: 9876543210

Asset Type: Car
Asset ID: KA01AB1234
Estimated Damage: 20000

Claim Type: Vehicle
Attachments: Yes
Initial Estimate: 20000
"""



# -----------------------------
# Field Extraction Function
# -----------------------------
def extract_field(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None

def extract_fields(text):
    fields = {
        "policyNumber": extract_field(r"Policy Number:\s*(.*)", text),
        "policyholderName": extract_field(r"Policyholder Name:\s*(.*)", text),
        "effectiveDates": extract_field(r"Effective Dates:\s*(.*)", text),

        "incidentDate": extract_field(r"Incident Date:\s*(.*)", text),
        "incidentTime": extract_field(r"Time:\s*(.*)", text),
        "location": extract_field(r"Location:\s*(.*)", text),
        "description": extract_field(r"Description:\s*(.*)", text),

        "claimant": extract_field(r"Claimant:\s*(.*)", text),
        "thirdParties": extract_field(r"Third Parties:\s*(.*)", text),
        "contactDetails": extract_field(r"Contact:\s*(.*)", text),

        "assetType": extract_field(r"Asset Type:\s*(.*)", text),
        "assetId": extract_field(r"Asset ID:\s*(.*)", text),
        "estimatedDamage": extract_field(r"Estimated Damage:\s*(\d+)", text),

        "claimType": extract_field(r"Claim Type:\s*(.*)", text),
        "attachments": extract_field(r"Attachments:\s*(.*)", text),
        "initialEstimate": extract_field(r"Initial Estimate:\s*(\d+)", text),
    }
    return fields

# -----------------------------
# Missing Fields Checker
# -----------------------------
def check_missing(fields):
    return [key for key, value in fields.items() if value is None]

# -----------------------------
# Routing Logic
# -----------------------------
def route_claim(fields, missing_fields):
    reasoning = []
    route = "Normal Processing"

    # Rule 1: Missing fields
    if missing_fields:
        route = "Manual Review"
        reasoning.append("Missing mandatory fields")

    # Rule 2: Fraud keywords
    if fields.get("description"):
        if any(word in fields["description"].lower() for word in ["fraud", "inconsistent", "staged"]):
            route = "Investigation Flag"
            reasoning.append("Fraud-related keywords detected")

    # Rule 3: Injury
    if fields.get("claimType") and fields["claimType"].lower() == "injury":
        route = "Specialist Queue"
        reasoning.append("Injury claim")

    # Rule 4: Fast-track
    if fields.get("estimatedDamage"):
        if int(fields["estimatedDamage"]) < 25000:
            route = "Fast-track"
            reasoning.append("Low damage amount")

    return route, ", ".join(reasoning)

# -----------------------------
# Main Execution
# -----------------------------
fields = extract_fields(fnol_text)
missing_fields = check_missing(fields)
route, reasoning = route_claim(fields, missing_fields)

output = {
    "extractedFields": fields,
    "missingFields": missing_fields,
    "recommendedRoute": route,
    "reasoning": reasoning
}

print(json.dumps(output, indent=4))





