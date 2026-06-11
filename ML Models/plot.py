import torch
import torchvision.models as models

models_to_export = {
    "alexnet": models.alexnet(weights="IMAGENET1K_V1"),
    "vgg16": models.vgg16(weights="IMAGENET1K_V1"),
    "resnet50": models.resnet50(weights="IMAGENET1K_V1"),
    "squeezenet": models.squeezenet1_0(weights="IMAGENET1K_V1"),
    "densenet": models.densenet121(weights="IMAGENET1K_V1"),
    "inception_v3": models.inception_v3(weights="IMAGENET1K_V1"),
    "shufflenet_v2": models.shufflenet_v2_x1_0(weights="IMAGENET1K_V1"),
    "googlenet": models.googlenet(weights="IMAGENET1K_V1"),
    "mobilenet_v2": models.mobilenet_v2(weights="IMAGENET1K_V1"),
    "resnext50": models.resnext50_32x4d(weights="IMAGENET1K_V1"),
    "wide_resnet50": models.wide_resnet50_2(weights="IMAGENET1K_V1"),
    "mnasnet": models.mnasnet1_0(weights="IMAGENET1K_V1"),
}

example = torch.rand(1,3,224,224)

for name, model in models_to_export.items():
    model.eval()
    traced = torch.jit.trace(model, example)
    traced.save(f"{name}.pt")
    print(f"Saved {name}.pt")

