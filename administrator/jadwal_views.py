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
    JadwalDokter,
    User,
)

from .forms import JadwalForm


@role_required(User.Role.ADMINISTRATOR)
def jadwal_list(request):

    keyword = request.GET.get("keyword", "")

    jadwal = JadwalDokter.objects.select_related(
        "dokter",
        "dokter__user",
    )

    if keyword:
        jadwal = jadwal.filter(
            Q(dokter__user__first_name__icontains=keyword)
            | Q(dokter__user__last_name__icontains=keyword)
            | Q(dokter__spesialisasi__icontains=keyword)
        )

    paginator = Paginator(jadwal, 10)

    page = request.GET.get("page")

    page_obj = paginator.get_page(page)

    return render(
        request,
        "administrator/jadwal/list.html",
        {
            "page_obj": page_obj,
            "keyword": keyword,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def jadwal_create(request):

    if request.method == "POST":

        form = JadwalForm(
            request.POST,
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Jadwal berhasil ditambahkan.",
            )

            return redirect(
                "administrator:jadwal_list"
            )

    else:

        form = JadwalForm()

    return render(
        request,
        "administrator/jadwal/form.html",
        {
            "form": form,
            "judul": "Tambah Jadwal",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def jadwal_update(request, pk):

    jadwal = get_object_or_404(
        JadwalDokter,
        pk=pk,
    )

    if request.method == "POST":

        form = JadwalForm(
            request.POST,
            instance=jadwal,
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Jadwal berhasil diperbarui.",
            )

            return redirect(
                "administrator:jadwal_list"
            )

    else:

        form = JadwalForm(
            instance=jadwal,
        )

    return render(
        request,
        "administrator/jadwal/form.html",
        {
            "form": form,
            "judul": "Edit Jadwal",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def jadwal_delete(request, pk):

    jadwal = get_object_or_404(
        JadwalDokter,
        pk=pk,
    )

    if request.method == "POST":

        jadwal.delete()

        messages.success(
            request,
            "Jadwal berhasil dihapus.",
        )

        return redirect(
            "administrator:jadwal_list"
        )

    return render(
        request,
        "administrator/jadwal/delete.html",
        {
            "jadwal": jadwal,
        },
    )