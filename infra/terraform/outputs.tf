output "service_uri" {
  description = "URL publique du service Cloud Run"
  value       = google_cloud_run_v2_service.service.uri
}
