"""Public green and sustainability bond frameworks, paired with their second-party opinion (SPO)
where the issuer publishes one. The SPO is a professional reviewer's verdict on the same document,
which makes it the first yardstick for the checker's output.

Mix on purpose: an African sovereign (Kenya), a G7 sovereign (UK green gilts) and a US
corporate (Alphabet), so the same checks run across very different issuers.
"""

ISSUERS = [
    {"id": "kenya-2019", "issuer": "Republic of Kenya", "type": "Sovereign", "region": "Africa",
     "framework": "https://data.sbfnetwork.org/sites/default/files/2024-06/Kenya-Sovereign-Green-Bond-Framework.pdf"},
    {"id": "uk-2025", "issuer": "UK Government (green gilts)", "type": "Sovereign", "region": "Europe",
     "framework": "https://assets.publishing.service.gov.uk/media/6925b8119fd433badebc3171/E03494062_UK_Government_Green_Financing_Framework_2025_WEB_ACCESSIBLE.pdf",
     "spo": "https://assets.publishing.service.gov.uk/media/6925e3c59fd433badebc31a1/HM_Treasury_Green_SPO_26NOV2025.pdf"},
    {"id": "alphabet-2020", "issuer": "Alphabet Inc.", "type": "Corporate", "region": "US",
     "framework": "https://www.gstatic.com/gumdrop/sustainability/alphabet-2020-sustainability-bond-framework.pdf",
     "spo": "https://connect.sustainalytics.com/hubfs/SFS/SFS%20-%20500th%20SPO/Alphabet-Sustainability-Bond-Framework-Second-Party-Opinion.pdf"},
]
# Tried and blocked or moved as of Dec 2026: Egypt 2022 (403), Nigeria 2025 (404), Singapore 2022 (404),
# PIF 2022 framework (403). Re-add when a stable public copy is found.
