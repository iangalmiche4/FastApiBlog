# APIs
resource "google_project_service" "run"        { service = "run.googleapis.com" }
resource "google_project_service" "artifact"   { service = "artifactregistry.googleapis.com" }
resource "google_project_service" "cloudbuild" { service = "cloudbuild.googleapis.com" }

# Service Cloud Run pointant sur l'image
resource "google_cloud_run_v2_service" "service" {
  name     = var.service_name
  location = var.region

  template {
    containers {
      image = var.image_uri
      ports { container_port = 8080 }
      env {
        name  = "APP_DB_PATH"
        value = "/tmp/app.db"
      }
      # (optionnel) ressources/scaling :
      # resources { limits = { memory = "512Mi", cpu = "1" } }
    }
    # (optionnel) scaling :
    # scaling { max_instance_count = 1 }
  }

  depends_on = [
    google_project_service.run,
    google_project_service.artifact,
    google_project_service.cloudbuild,
  ]
}

# Rendre le service public
resource "google_cloud_run_v2_service_iam_member" "public_invoker" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.service.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
