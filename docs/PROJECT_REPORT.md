# WasteLens AI project report

## Abstract
WasteLens AI is a local-first platform for structured e-waste assessment and recovery decisions.

## Problem and objectives
Collectors and repair organisations need consistent identification, condition capture, traceability and recovery guidance without relying on paid services. The MVP records evidence and keeps AI limitations visible.

## Proposed system
The system combines React, FastAPI, SQLite, local files and a transfer-learning computer-vision pipeline. Manual evidence is preserved when a suitable e-waste model is unavailable.

## AI methodology
MobileNetV3 is selected for lightweight laptop inference. It is a general ImageNet backbone, so an e-waste-specific labelled dataset and held-out evaluation are required before genuine classifier deployment. Future work adds component detection, battery inspection and damage models.

## Modules and database
Modules cover assessment, inventory, analytics, rates, reports, AI service, dataset validation, training and evaluation. SQLite stores assessments, components, feedback and rate cards.

## Testing and limitations
Tests cover API health, persistence, upload validation, fallback inference, CSV and PDF generation. There are no production accuracy claims because no labelled dataset or fine-tuned checkpoint is included. Rates are user-supplied; automatic physical condition detection is not implemented.

## Future scope
Add licensed data, source-aware splits, fine-tuning, calibration, specialised detectors, authentication and audited rate sources.

## References and licensing
PyTorch/Torchvision documentation and ImageNet are referenced as the backbone ecosystem. Dataset contributors must record the specific image licence and source in project metadata.
