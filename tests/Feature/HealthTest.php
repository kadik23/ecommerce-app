<?php

namespace Tests\Feature;

use Illuminate\Support\Facades\DB;
use RuntimeException;
use Tests\TestCase;

class HealthTest extends TestCase
{
    public function test_health_reports_the_running_revision(): void
    {
        config(['app.revision' => 'test-revision']);
        DB::shouldReceive('selectOne')->once()->with('select 1')->andReturn((object) [1]);

        $this->getJson('/healthz')->assertOk()
            ->assertJson(['status' => 'ok', 'revision' => 'test-revision']);
    }

    public function test_database_errors_do_not_leak_details(): void
    {
        DB::shouldReceive('selectOne')->once()->andThrow(new RuntimeException('private'));

        $this->getJson('/healthz')->assertStatus(503)
            ->assertJson(['status' => 'unavailable'])->assertDontSee('private');
    }
}
