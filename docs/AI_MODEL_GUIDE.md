# AI model guide

The initial architecture uses MobileNetV3-Large through torchvision as a transfer-learning backbone. MobileNetV3 was originally trained for general ImageNet image classification; those labels are not e-waste labels. WasteLens does not map ImageNet outputs to the product taxonomy.

Add licensed images using `data/annotations.sample.csv` and include a stable `source_id`. Validate images before splitting. Keep source IDs together across train, validation and test sets. Fine-tune the classification head for the shared taxonomy, record class mappings and evaluate accuracy, precision, recall, F1 and a confusion matrix on a held-out test set.

The shared taxonomy now covers consumer devices, office/network equipment, power items, boards, storage, displays, input devices, cooling, sensors and other recoverable parts. It is an operational e-waste taxonomy, not a legal determination of whether a material is regulated in a particular jurisdiction.

Confidence is a model score, not guaranteed real-world accuracy. The configured threshold requires calibration against validation data. No checkpoint, dataset or metrics are bundled in this MVP.

The training command performs source-grouped splitting, augmentation, weighted loss, early stopping, checkpoint saving and held-out evaluation. The evaluation utility calculates accuracy, precision, recall, F1, per-class metrics and a confusion matrix from saved predictions.
