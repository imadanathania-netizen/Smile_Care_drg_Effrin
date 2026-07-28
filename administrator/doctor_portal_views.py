from django.http import HttpResponse


def dashboard(request):
    return HttpResponse("Dashboard Dokter")


def schedule_list(request):
    return HttpResponse("Jadwal Dokter")


def reservation_list(request):
    return HttpResponse("Daftar Reservasi")


def reservation_detail(request, pk):
    return HttpResponse(f"Detail Reservasi {pk}")


def medical_record(request, pk):
    return HttpResponse(f"Rekam Medis {pk}")


def profile(request):
    return HttpResponse("Profil Dokter")