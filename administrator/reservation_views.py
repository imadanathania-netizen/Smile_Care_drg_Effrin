from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from administrator.decorators import role_required
from administrator.models import Reservasi, User


@role_required(User.Role.ADMINISTRATOR)
def reservation_list(request):
    keyword = request.GET.get("keyword", "").strip()
    status = request.GET.get("status", "").strip()
    reservasi = Reservasi.objects.select_related(
        "pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user", "diproses_oleh"
    ).order_by("-dibuat_pada")
    if keyword:
        reservasi = reservasi.filter(
            Q(pasien__first_name__icontains=keyword)
            | Q(pasien__last_name__icontains=keyword)
            | Q(pasien__nik__icontains=keyword)
            | Q(pasien__username__icontains=keyword)
            | Q(layanan__nama__icontains=keyword)
            | Q(jadwal__dokter__user__first_name__icontains=keyword)
            | Q(jadwal__dokter__user__last_name__icontains=keyword)
        )
    if status in dict(Reservasi.Status.choices):
        reservasi = reservasi.filter(status=status)
    page_obj = Paginator(reservasi, 10).get_page(request.GET.get("page"))
    return render(request, "administrator/reservasi/list.html", {
        "page_obj": page_obj,
        "keyword": keyword,
        "status": status,
        "status_list": Reservasi.Status.choices,
    })


@role_required(User.Role.ADMINISTRATOR)
def reservation_detail(request, pk):
    reservasi = get_object_or_404(
        Reservasi.objects.select_related(
            "pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user", "diproses_oleh"
        ).prefetch_related("riwayat_status"),
        pk=pk,
    )
    return render(request, "administrator/reservasi/detail.html", {"reservasi": reservasi})


@role_required(User.Role.ADMINISTRATOR)
def reservation_delete(request, pk):
    reservasi = get_object_or_404(Reservasi, pk=pk)
    if request.method == "POST":
        try:
            reservasi.delete()
            messages.success(request, "Registrasi kunjungan berhasil dihapus.")
            return redirect("administrator:reservation_list")
        except ProtectedError:
            messages.error(request, "Registrasi kunjungan tidak dapat dihapus karena masih memiliki data terkait.")
            return redirect("administrator:reservation_detail", pk=pk)
    return render(request, "administrator/reservasi/delete.html", {"reservasi": reservasi})
