<?php

namespace Tests\Feature;

use Tests\TestCase;

class DashboardAccessTest extends TestCase
{
    public function test_home_redirects_to_the_dashboard(): void
    {
        $this->get('/')->assertRedirectToRoute('admin');
    }

    public function test_guests_must_log_in_to_view_the_dashboard(): void
    {
        $this->get(route('admin'))->assertRedirectToRoute('login');
    }
}
