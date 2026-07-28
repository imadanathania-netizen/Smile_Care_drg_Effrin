from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from administrator.decorators import role_required
from administrator.models import (
    Layanan,
    User,
)

from .forms import LayananForm


@role_required(User.Role.ADMINISTRATOR)
def service_list(request):
    keyword = request.GET.get("keyword", "")

    layanan = Layanan.objects.order_by("nama")

    if keyword:
        layanan = layanan.filter(
            Q(nama__icontains=keyword)
            | Q(deskripsi__icontains=keyword)
        )

    page_obj = Paginator(
        layanan,
        10,
    ).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "administrator/layanan/list.html",
        {
            "page_obj": page_obj,
            "keyword": keyword,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def service_create(request):
    if request.method == "POST":
        form = LayananForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Layanan berhasil ditambahkan.",
            )

            return redirect(
                "administrator:service_list",
            )

    else:
        form = LayananForm()

    return render(
        request,
        "administrator/layanan/form.html",
        {
            "form": form,
            "judul": "Tambah Layanan",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def service_update(request, pk):
    layanan = get_object_or_404(
        Layanan,
        pk=pk,
    )

    if request.method == "POST":
        form = LayananForm(
            request.POST,
            instance=layanan,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Layanan berhasil diperbarui.",
            )

            return redirect(
                "administrator:service_list",
            )

    else:
        form = LayananForm(
            instance=layanan,
        )

    return render(
        request,
        "administrator/layanan/form.html",
        {
            "form": form,
            "judul": "Edit Layanan",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def service_delete(request, pk):
    layanan = get_object_or_404(
        Layanan,
        pk=pk,
    )

    if request.method == "POST":
        layanan.delete()

        messages.success(
            request,
            "Layanan berhasil dihapus.",
        )

        return redirect(
            "administrator:service_list",
        )

    return render(
        request,
        "administrator/layanan/delete.html",
        {
            "layanan": layanan,
        },
    )