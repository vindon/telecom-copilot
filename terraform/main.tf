# Reference Terraform for AWS deployment of Telecom AI Copilot
# This is a production-grade skeleton. Expand with modules for real use.

provider "aws" {
  region = var.aws_region
}

module "vpc" {
  source  = "./modules/vpc"
  name    = "telecom-copilot"
}

module "eks" {
  source          = "./modules/eks"
  cluster_name    = var.cluster_name
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnets
  node_group_size = 3
}

module "rds" {
  source             = "./modules/rds"
  identifier         = "telecom-copilot-db"
  vpc_id             = module.vpc.vpc_id
  subnet_ids         = module.vpc.private_subnets
  instance_class     = "db.r6g.large"
  allocated_storage  = 100
}

module "elasticache" {
  source          = "./modules/redis"
  cluster_id      = "telecom-copilot-redis"
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnets
  node_type       = "cache.r7g.large"
}

resource "aws_ecr_repository" "backend" {
  name = "telecom-copilot-backend"
}

resource "aws_ecr_repository" "frontend" {
  name = "telecom-copilot-frontend"
}

output "eks_cluster_endpoint" {
  value = module.eks.cluster_endpoint
}
