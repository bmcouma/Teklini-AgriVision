from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import CropBatchForm, CropTypeForm, FarmForm, FieldForm
from .models import CropBatch, CropType, Farm, Field


@login_required
def manage_farms(request):
    form = FarmForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        farm = form.save(commit=False)
        farm.owner = request.user
        farm.save()
        return redirect("farm-management")
    return render(request, "farms/manage.html", {"form": form, "farms": Farm.objects.filter(owner=request.user)})


@login_required
def manage_fields(request):
    form = FieldForm(request.POST or None)
    form.fields["farm"].queryset = Farm.objects.filter(owner=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("field-management")
    return render(
        request, "farms/manage.html", {"form": form, "fields": Field.objects.filter(farm__owner=request.user)}
    )


@login_required
def manage_batches(request):
    form = CropBatchForm(request.POST or None)
    form.fields["field"].queryset = Field.objects.filter(farm__owner=request.user)
    form.fields["crop_type"].queryset = CropType.objects.all()
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("batch-management")
    return render(
        request,
        "farms/manage.html",
        {"form": form, "batches": CropBatch.objects.filter(field__farm__owner=request.user)},
    )


@login_required
def manage_crop_types(request):
    form = CropTypeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("crop-type-management")
    return render(request, "farms/manage.html", {"form": form, "crop_types": CropType.objects.all()})