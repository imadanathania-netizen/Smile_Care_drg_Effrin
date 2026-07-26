from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from administrator.decorators import role_required
from administrator.models import ProfilDokter, User

from .forms import DokterForm


@role_required(User.Role.ADMINISTRATOR)
def doctor_list(request):
    keyword = request.GET.get("keyword", "").strip()

    doctors = (
        ProfilDokter.objects
        .select_related("user")
        .order_by("-aktif", "user__first_name", "user__last_name")
    )

    if keyword:
        doctors = doctors.filter(
            Q(user__first_name__icontains=keyword)
            | Q(user__last_name__icontains=keyword)
            | Q(user__username__icontains=keyword)
            | Q(user__email__icontains=keyword)
            | Q(spesialisasi__icontains=keyword)
            | Q(nomor_sip__icontains=keyword)
        )

    page_obj = Paginator(doctors, 10).get_page(request.GET.get("page"))

    return render(
        request,
        "administrator/dokter/list.html",
        {
            "page_obj": page_obj,
            "keyword": keyword,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def doctor_create(request):
    if request.method == "POST":
        form = DokterForm(request.POST, request.FILES)

        if form.is_valid():
            dokter = form.save()
            messages.success(
                request,
                f"Data {dokter.nama_dokter} berhasil ditambahkan.",
            )
            return redirect("administrator:doctor_list")
    else:
        form = DokterForm()

    return render(
        request,
        "administrator/dokter/form.html",
        {
            "form": form,
            "judul": "Tambah Dokter",
            "subjudul": (
                "Buat akun dokter sekaligus profil praktiknya. "
                "Dokter aktif akan tersedia pada pengelolaan jadwal."
            ),
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def doctor_update(request, pk):
    dokter = get_object_or_404(ProfilDokter, pk=pk)

    if request.method == "POST":
        form = DokterForm(
            request.POST,
            request.FILES,
            instance=dokter,
        )

        if form.is_valid():
            dokter = form.save()
            messages.success(
                request,
                f"Data {dokter.nama_dokter} berhasil diperbarui.",
            )
            return redirect("administrator:doctor_list")
    else:
        form = DokterForm(instance=dokter)

    return render(
        request,
        "administrator/dokter/form.html",
        {
            "form": form,
            "judul": f"Edit {dokter.nama_dokter}",
            "subjudul": (
                "Kosongkan sandi apabila tidak ingin mengganti sandi akun dokter."
            ),
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def doctor_delete(request, pk):
    dokter = get_object_or_404(
        ProfilDokter.objects.select_related("user"),
        pk=pk,
    )

    if request.method == "POST":
        nama = dokter.nama_dokter
        user = dokter.user

        try:
            with transaction.atomic():
                dokter.delete()
                user.delete()

            messages.success(
                request,
                f"Data {nama} berhasil dihapus.",
            )
        except ProtectedError:
            dokter.aktif = False
            dokter.save(update_fields=["aktif", "diperbarui_pada"])
            user.is_active = False
            user.save(update_fields=["is_active"])

            messages.warning(
                request,
                (
                    f"{nama} memiliki jadwal atau riwayat pelayanan sehingga "
                    "tidak dapat dihapus. Akun dan profil dokter telah dinonaktifkan."
                ),
            )

        return redirect("administrator:doctor_list")

    return render(
        request,
        "administrator/dokter/delete.html",
        {
            "dokter": dokter,
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def doctor_toggle(request, pk):
    dokter = get_object_or_404(
        ProfilDokter.objects.select_related("user"),
        pk=pk,
    )

    if request.method != "POST":
        return redirect("administrator:doctor_list")

    dokter.aktif = not dokter.aktif
    dokter.user.is_active = dokter.aktif

    with transaction.atomic():
        dokter.save(update_fields=["aktif", "diperbarui_pada"])
        dokter.user.save(update_fields=["is_active"])

    status = "diaktifkan" if dokter.aktif else "dinonaktifkan"
    messages.success(
        request,
        f"{dokter.nama_dokter} berhasil {status}.",
    )
    return redirect("administrator:doctor_list")
