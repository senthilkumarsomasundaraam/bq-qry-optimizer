terraform {
  required_providers {
    google = { source = "hashicorp/google", version = "~> 5.0" }
  }
}

provider "google" {
  project = var.finops_project
  region  = var.region
}

variable "finops_project" {}
variable "org_id"         {}
variable "region"         { default = "us-central1" }

resource "google_bigquery_dataset" "finops" {
  dataset_id = "finops"
  location   = "US"
}

resource "google_bigquery_table" "sessions" {
  dataset_id = google_bigquery_dataset.finops.dataset_id
  table_id   = "sessions"
  schema     = file("schemas/sessions.json")
  time_partitioning { type = "DAY"; field = "captured_at" }
  clustering = ["project_id", "user_email"]
}

resource "google_bigquery_table" "alert_log" {
  dataset_id = google_bigquery_dataset.finops.dataset_id
  table_id   = "alert_log"
  schema     = file("schemas/alert_log.json")
  time_partitioning { type = "DAY"; field = "fired_at" }
}

resource "google_bigquery_table" "optimization_runs" {
  dataset_id = google_bigquery_dataset.finops.dataset_id
  table_id   = "optimization_runs"
  schema     = file("schemas/optimization_runs.json")
  time_partitioning { type = "DAY"; field = "created_at" }
}

resource "google_pubsub_topic" "sessions" { name = "finops-sessions" }
resource "google_pubsub_subscription" "sessions_sub" {
  name  = "finops-sessions-sub"
  topic = google_pubsub_topic.sessions.name
  ack_deadline_seconds = 60
}

resource "google_cloud_run_v2_service" "api" {
  name     = "finops-api"
  location = var.region
  template {
    containers {
      image = "gcr.io/${var.finops_project}/finops-api:latest"
      env { name = "GCP_ORG_ID";        value = var.org_id }
      env { name = "GCP_FINOPS_PROJECT"; value = var.finops_project }
      resources { limits = { cpu = "2"; memory = "2Gi" } }
    }
    scaling { min_instance_count = 1; max_instance_count = 5 }
  }
}

resource "google_cloud_scheduler_job" "lrsc" {
  name      = "finops-lrsc-trigger"
  schedule  = "* * * * *"
  time_zone = "UTC"
  http_target {
    uri         = "${google_cloud_run_v2_service.api.uri}/health"
    http_method = "GET"
  }
}
