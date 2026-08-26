# Third-Party Notices

## Laboro Tomato dataset

The prototype notebook downloads the Laboro Tomato dataset from `assets.laboro.ai.s3.amazonaws.com/laborotomato/laboro_tomato.zip`. The repository does not contain the dataset license or a full attribution statement. Do not redistribute that dataset or claim ownership until its current terms are verified.

## Ultralytics YOLO

The prototype trains and runs an Ultralytics YOLO model. Review the current Ultralytics license and usage terms before distributing the model or operating this application commercially. This project does not claim ownership of Ultralytics code.

## Local model provenance

`best.pt` is documented by the original notebook as a model trained from `yolov8s.pt` on the Laboro Tomato dataset, with the classes `green`, `half_ripened`, and `fully_ripened`. The notebook reports test mAP50 `0.850` and mAP50-95 `0.674`. The repository does not include a model card, training run manifest, dataset license, or cryptographic checksum, so this provenance is treated as self-reported and unverified.
