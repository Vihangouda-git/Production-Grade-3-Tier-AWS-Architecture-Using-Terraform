variable "project_name" {
  description = "three-tier-architecture-project"
  type        = string
  default     = "three-tier-architecture"
}

#Hi
variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "availability_zones" {
  description = "Availability zones for the infrastructure"
  type        = list(string)
  default     = ["ap-south-1a", "ap-south-1b"]
}