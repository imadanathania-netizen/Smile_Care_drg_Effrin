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
def schedule_list(request):
    keyword = request.GET.get("keyword", "")

    schedules = (
        JadwalDokter.objects
        .select_related(
            "dokter",
            "dokter__user",
        )
        .order_by(
            "-tanggal",
            "jam_mulai",
        )
    )

    if keyword:
        schedules = schedules.filter(
            Q(
                dokter__user__first_name__icontains=keyword,
            )
            | Q(
                dokter__user__last_name__icontains=keyword,
            )
            | Q(
                dokter__user__username__icontains=keyword,
            )
            | Q(
                dokter__spesialisasi__icontains=keyword,
            )
        )

    page_obj = Paginator(
        schedules,
        10,
    ).get_page(
        request.GET.get("page"),
    )

    return render(
        request,
        "administrator/jadwal/list.html",
        {
            "page_obj": page_obj,
            "keyword": keyword,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def schedule_create(request):
    if request.method == "POST":
        form = JadwalForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Jadwal dokter berhasil ditambahkan.",
            )

            return redirect(
                "administrator:schedule_list",
            )

    else:
        form = JadwalForm()

    return render(
        request,
        "administrator/jadwal/form.html",
        {
            "form": form,
            "judul": "Tambah Jadwal Dokter",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def schedule_update(request, pk):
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
                "Jadwal dokter berhasil diperbarui.",
            )

            return redirect(
                "administrator:schedule_list",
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
            "judul": "Edit Jadwal Dokter",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def schedule_delete(request, pk):
    jadwal = get_object_or_404(
        JadwalDokter,
        pk=pk,
    )

    if request.method == "POST":
        jadwal.delete()

        messages.success(
            request,
            "Jadwal dokter berhasil dihapus.",
        )

        return redirect(
            "administrator:schedule_list",
        )

    return render(
        request,
        "administrator/jadwal/delete.html",
        {
            "jadwal": jadwal,
        },
    )