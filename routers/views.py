from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from accounts.models import Profile
from .models import Router


@login_required
def router_dashboard(request):

    profile = getattr(request.user, 'profile', None)

    if profile is None:
        messages.error(request, 'Your account has no assigned profile.')
        return redirect('login')

    if request.method == 'POST':

        action = request.POST.get('action')

        if action not in ['disconnect', 'select']:
            messages.error(request, 'Invalid router action.')
            return redirect('router_dashboard')

        with transaction.atomic():

            # Lock the user's profile to prevent simultaneous updates.
            profile = Profile.objects.select_for_update().filter(
                user=request.user
            ).first()

            if profile is None:
                messages.error(
                    request,
                    'Your account has no assigned profile.'
                )
                return redirect('login')

            current_router_id = profile.selected_router_id

            if action == 'disconnect':

                if current_router_id:
                    current_router = Router.objects.select_for_update().filter(
                        pk=current_router_id
                    ).first()

                    if current_router:
                        current_router.connected_users = max(
                            0, current_router.connected_users - 1
                        )
                        current_router.save(
                            update_fields=['connected_users']
                        )

                        messages.success(
                            request,
                            f'You have disconnected from {current_router.name}.'
                        )

                    profile.selected_router = None
                    profile.save(update_fields=['selected_router'])

                else:
                    messages.info(
                        request,
                        'You are not connected to any router.'
                    )

                return redirect('router_dashboard')

            # Router selection
            router_id = request.POST.get('router_id')

            try:
                router_id = int(router_id)
            except (TypeError, ValueError):
                messages.error(request, 'Please select a valid router.')
                return redirect('router_dashboard')

            if router_id <= 0:
                messages.error(request, 'Please select a valid router.')
                return redirect('router_dashboard')

            # Lock both routers in a consistent order.
            router_ids = {router_id}

            if current_router_id:
                router_ids.add(current_router_id)

            locked_routers = {
                router.pk: router
                for router in Router.objects.select_for_update()
                .filter(pk__in=router_ids)
                .order_by('pk')
            }

            router = locked_routers.get(router_id)

            if router is None:
                messages.error(request, 'The selected router does not exist.')
                return redirect('router_dashboard')

            current_router = locked_routers.get(current_router_id)

            if current_router_id == router.pk:
                messages.info(
                    request,
                    'You are already using this router.'
                )

            elif not router.is_available:
                messages.error(
                    request,
                    'This router is currently unavailable.'
                )

            elif router.connected_users >= router.max_capacity:
                messages.error(
                    request,
                    'This router is already full.'
                )

            else:

                if current_router:
                    current_router.connected_users = max(
                        0, current_router.connected_users - 1
                    )
                    current_router.save(
                        update_fields=['connected_users']
                    )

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
