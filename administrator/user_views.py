from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .decorators import role_required
from .forms import PenggunaForm
from .models import User


@role_required(User.Role.ADMINISTRATOR)
def user_list(request):
    keyword = request.GET.get("keyword", "").strip()
    role = request.GET.get("role", "").strip()

    pengguna = User.objects.order_by(
        "role",
        "first_name",
        "username",
    )

    if keyword:
        pengguna = pengguna.filter(
            Q(first_name__icontains=keyword)
            | Q(last_name__icontains=keyword)
            | Q(username__icontains=keyword)
            | Q(email__icontains=keyword)
            | Q(nik__icontains=keyword)
            | Q(nomor_whatsapp__icontains=keyword)
        )

    if role in dict(User.Role.choices):
        pengguna = pengguna.filter(role=role)

    page_obj = Paginator(
        pengguna,
        12,
    ).get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "keyword": keyword,
        "role": role,
        "role_list": User.Role.choices,
    }

    return render(
        request,
        "administrator/pengguna/list.html",
        context,
    )


@role_required(User.Role.ADMINISTRATOR)
def user_create(request):
    if request.method == "POST":
        form = PenggunaForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                (
                    f"Akun {user.nama_lengkap} dengan role "
                    f"{user.nama_role} berhasil dibuat."
                ),
            )

            return redirect(
                "administrator:user_list"
            )
    else:
        form = PenggunaForm()

    return render(
        request,
        "administrator/pengguna/form.html",
        {
            "form": form,
            "judul": "Tambah Pengguna",
            "mode": "tambah",
        },
    )


@role_required(User.Role.ADMINISTRATOR)
def user_update(request, pk):
    user = get_object_or_404(
        User,
        pk=pk,
    )

    if user.role == User.Role.DOKTER:
        try:
            profil = user.profil_dokter
        except User.profil_dokter.RelatedObjectDoesNotExist:
            profil = None

        if profil:
            messages.info(
                request,
                (
                    "Akun dokter dikelola melalui menu Data Dokter "
                    "agar profil dan SIP tetap konsisten."
                ),
            )

            return redirect(
                "administrator:doctor_update",
                pk=profil.pk,
            )

    if request.method == "POST":
        form = PenggunaForm(
            request.POST,
            instance=user,
        )

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                f"Data {user.nama_lengkap} berhasil diperbarui.",
            )

            return redirect(
                "administrator:user_list"
            )
    else:
        form = PenggunaForm(
            instance=user,
        )

    return render(
        request,
        "administrator/pengguna/form.html",
        {
            "form": form,
            "judul": "Edit Pengguna",
            "mode": "edit",
            "objek": user,
        },
    )


@require_POST
@role_required(User.Role.ADMINISTRATOR)
def user_toggle(request, pk):
    user = get_object_or_404(
        User,
        pk=pk,
    )

    if user.pk == request.user.pk:
        messages.error(
            request,
            "Administrator tidak dapat menonaktifkan akunnya sendiri.",
        )

        return redirect(
            "administrator:user_list"
        )

    user.is_active = not user.is_active
    user.save(
        update_fields=["is_active"]
    )

    status = (
        "diaktifkan"
        if user.is_active
        else "dinonaktifkan"
    )

    messages.success(
        request,
        f"Akun {user.nama_lengkap} berhasil {status}.",
    )

    return redirect(
        "administrator:user_list"
    )


@role_required(User.Role.ADMINISTRATOR)
def user_delete(request, pk):
    user = get_object_or_404(
        User,
        pk=pk,
    )

    if user.pk == request.user.pk:
        messages.error(
            request,
            "Administrator tidak dapat menghapus akunnya sendiri.",
        )

        return redirect(
            "administrator:user_list"
        )

    if request.method == "POST":
        try:
            nama = user.nama_lengkap
            user.delete()

            messages.success(
                request,
                f"Akun {nama} berhasil dihapus.",
            )

        except ProtectedError:
            messages.error(
                request,
                (
                    "Akun tidak dapat dihapus karena memiliki data "
                    "registrasi kunjungan, jadwal, atau rekam medis. "
                    "Nonaktifkan akun sebagai gantinya."
                ),
            )

        return redirect(
            "administrator:user_list"
        )

    return render(
        request,
        "administrator/pengguna/delete.html",
        {
            "objek": user,
        },
    )