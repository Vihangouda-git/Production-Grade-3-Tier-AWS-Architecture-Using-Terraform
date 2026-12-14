terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.0"
    }
  }
}

variable "filename" {
  description = "The name of the local file to create."
  type        = string
  default     = "output_file.txt"
}

resource "local_file" "hello_file" {
  content  = "Hello from a local model!"
  filename = var.filename
}

output "file_path" {
  description = "The path to the created local file."
  value       = local_file.hello_file.filename
}
