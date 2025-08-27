variable "project_id"   { type = string }
variable "region"       { type = string  default = "europe-west1" }
variable "service_name" { type = string  default = "fastapi-blog-api" }
# image déjà poussée dans Artifact Registry :
variable "image_uri"    { type = string }
