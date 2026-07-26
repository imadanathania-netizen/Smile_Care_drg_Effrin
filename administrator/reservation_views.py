from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.utils import timezone

from administrator.decorators import role_required
from administrator.models import (
    Reservasi,
    RiwayatStatusReservasi,
    User,
)


STATUS_DAPAT_DIKELOLA_ADMIN = {
    Reservasi.Status.MENUNGGU,
    Reservasi.Status.DITERIMA,
    Reservasi.Status.DITOLAK,
    Reservasi.Status.DIJADWALKAN_ULANG,
    Reservasi.Status.DIBATALKAN,
}
STATUS_LIST_ADMIN = [
    pilihan
    for pilihan in Reservasi.Status.choices
    if pilihan[0] in STATUS_DAPAT_DIKELOLA_ADMIN
]


@role_required(User.Role.ADMINISTRATOR)
def reservation_list(request):
    keyword = request.GET.get("keyword", "")
    status = request.GET.get("status", "")

    reservasi = (
        Reservasi.objects
        .select_related(
            "pasien",
            "layanan",
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
        )
        .order_by("-dibuat_pada")
    )

    if keyword:
        reservasi = reservasi.filter(
            Q(
                pasien__first_name__icontains=keyword,
            )
            | Q(
                pasien__last_name__icontains=keyword,
            )
            | Q(
                pasien__username__icontains=keyword,
            )
            | Q(
                layanan__nama__icontains=keyword,
            )
            | Q(
                jadwal__dokter__user__first_name__icontains=keyword,
            )
            | Q(
                jadwal__dokter__user__last_name__icontains=keyword,
            )
        )

    if status:
        reservasi = reservasi.filter(
            status=status,
        )

    page_obj = Paginator(
        reservasi,
        10,
    ).get_page(
        request.GET.get("page"),
    )

    return render(
        request,
        "administrator/reservasi/list.html",
        {
            "page_obj": page_obj,
            "keyword": keyword,
            "status": status,
            "status_list": Reservasi.Status.choices,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def reservation_detail(request, pk):
    reservasi = get_object_or_404(
        Reservasi.objects
        .select_related(
            "pasien",
            "layanan",
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
        )
        .prefetch_related(
            "riwayat_status",
        ),
        pk=pk,
    )

    return render(
        request,
        "administrator/reservasi/detail.html",
        {
            "reservasi": reservasi,
            "status_list": STATUS_LIST_ADMIN,
            "boleh_diproses_admin": reservasi.status in STATUS_DAPAT_DIKELOLA_ADMIN,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def reservation_update_status(request, pk):
    reservasi = get_object_or_404(
        Reservasi,
        pk=pk,
    )

    if request.method != "POST":
        return redirect(
            "administrator:reservation_detail",
            pk=pk,
        )

    status_baru = request.POST.get(
        "status",
    )

    alasan = request.POST.get(
        "alasan",
        "",
    ).strip()

    if status_baru not in dict(STATUS_LIST_ADMIN):
        messages.error(
            request,
            "Status reservasi tidak valid.",
        )

        return redirect(
            "administrator:reservation_detail",
            pk=pk,
        )

    status_perlu_alasan = {
        Reservasi.Status.DITOLAK,
        Reservasi.Status.DIJADWALKAN_ULANG,
        Reservasi.Status.DIBATALKAN,
    }
    if status_baru in status_perlu_alasan and not alasan:
        messages.error(
            request,
            "Alasan atau catatan wajib diisi untuk status tersebut agar pasien memahami keputusan klinik.",
        )
        return redirect(
            "administrator:reservation_detail",
            pk=pk,
        )

    status_lama = reservasi.status

    reservasi.status = status_baru
    reservasi.alasan = alasan
    reservasi.diproses_oleh = request.user
    reservasi.diproses_pada = timezone.now()

    if (
        status_baru == Reservasi.Status.DITERIMA
        and reservasi.nomor_antrean is None
    ):
        nomor_terakhir = (
            Reservasi.objects.filter(
                jadwal=reservasi.jadwal,
                nomor_antrean__isnull=False,
            )
            .exclude(
                pk=reservasi.pk,
            )
            .order_by(
                "-nomor_antrean",
            )
            .first()
        )

        reservasi.nomor_antrean = (
            nomor_terakhir.nomor_antrean + 1
            if nomor_terakhir
            else 1
        )

    reservasi.save()

    RiwayatStatusReservasi.objects.create(
        reservasi=reservasi,
        status_sebelumnya=status_lama,
        status_baru=status_baru,
        dilakukan_oleh=request.user,
        catatan=alasan,
    )

    messages.success(
        request,
        "Status reservasi berhasil diperbarui.",
    )

    return redirect(
        "administrator:reservation_detail",
        pk=pk,
    )


@role_required(User.Role.ADMINISTRATOR)
def reservation_delete(request, pk):
    reservasi = get_object_or_404(
        Reservasi,
        pk=pk,
    )

    if request.method == "POST":
        try:
            reservasi.delete()

            messages.success(
                request,
                "Reservasi berhasil dihapus.",
            )

            return redirect(
                "administrator:reservation_list",
            )

        except ProtectedError:
            messages.error(
                request,
                (
                    "Reservasi tidak dapat dihapus "
                    "karena masih memiliki data terkait."
                ),
            )

            return redirect(
                "administrator:reservation_detail",
                pk=pk,
            )

    return render(
        request,
        "administrator/reservasi/delete.html",
        {
            "reservasi": reservasi,
        },
    )