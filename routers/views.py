from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Router


@login_required
def router_dashboard(request):
    profile = getattr(request.user, 'profile', None)

    if profile is None:
        messages.error(request, 'Your account has no assigned profile.')
        return redirect('login')

    if request.method == 'POST':

        # Disconnect from the currently selected router
        if request.POST.get('action') == 'disconnect':

            with transaction.atomic():
                if profile.selected_router_id:
                    router = Router.objects.select_for_update().get(
                        pk=profile.selected_router_id
                    )

                    router.connected_users = max(
                        0, router.connected_users - 1
                    )
                    router.save(update_fields=['connected_users'])

                    profile.selected_router = None
                    profile.save(update_fields=['selected_router'])

                    messages.success(
                        request,
                        f'You have disconnected from {router.name}.'
                    )
                else:
                    messages.info(
                        request,
                        'You are not connected to any router.'
                    )

            return redirect('router_dashboard')

        # Select a router
        router_id = request.POST.get('router_id')

        with transaction.atomic():
            router = get_object_or_404(
                Router.objects.select_for_update(),
                pk=router_id
            )

            current_router = profile.selected_router

            if current_router and current_router.pk == router.pk:
                messages.info(request, 'You are already using this router.')

            elif not router.is_available:
                messages.error(request, 'This router is currently unavailable.')

            elif router.connected_users >= router.max_capacity:
                messages.error(request, 'This router is already full.')

            else:
                if current_router:
                    old_router = Router.objects.select_for_update().get(
                        pk=current_router.pk
                    )
                    old_router.connected_users = max(
                        0, old_router.connected_users - 1
                    )
                    old_router.save(update_fields=['connected_users'])

                router.connected_users += 1
                router.save(update_fields=['connected_users'])

                profile.selected_router = router
                profile.save(update_fields=['selected_router'])

                messages.success(
                    request,
                    f'You are now connected to {router.name}!'
                )

        return redirect('router_dashboard')

    routers = Router.objects.all().order_by('name')

    return render(request, 'accounts/dashboard.html', {
        'routers': routers,
        'profile': profile,
    })
