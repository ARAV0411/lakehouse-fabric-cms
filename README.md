I built a Microsoft Fabric Medallion Lakehouse for CMS clinical quality measures:

🔹 Bronze — OpenEMR ingest via parameterized pipeline (Delta, V-Order)
🔹 Silver — Unified clinical model with patient, encounter & readmission facts
🔹 Gold — CMS 30-day readmission measure (HRRP) ready for reporting

Tech stack: Microsoft Fabric · Apache Spark · Delta Lake · SQL · Python . OpenEMR
