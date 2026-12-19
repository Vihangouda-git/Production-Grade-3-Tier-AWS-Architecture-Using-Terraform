# Latest Amazon Linux 2023 AMI

data "aws_ssm_parameter" "al2023_ami" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}
# EC2 Launch Template

resource "aws_launch_template" "app" {
  name_prefix   = "${var.project_name}-app-"
  image_id      = data.aws_ssm_parameter.al2023_ami.value
  instance_type = "t3.micro"
  iam_instance_profile {
    name = aws_iam_instance_profile.app.name
  }
  
  vpc_security_group_ids = [aws_security_group.app.id]

  monitoring {
    enabled = true
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  block_device_mappings {
    device_name = "/dev/xvda"

    ebs {
      volume_size           = 8
      volume_type           = "gp3"
      encrypted             = true
      delete_on_termination = true
    }
  }

  user_data = base64encode(<<-EOF
    #!/bin/bash
    dnf update -y
    dnf install -y httpd

    mkdir -p /var/www/html

    cat > /var/www/html/index.html <<'HTML'
    <!DOCTYPE html>
    <html>
    <head>
      <title>Three Tier Architecture</title>
    </head>
    <body>
      <h1>Production Grade Three Tier AWS Architecture</h1>
      <h2>Application Server Running Successfully!</h2>
      <p>Deployed using Terraform and Amazon EC2.</p>
    </body>
    </html>
    HTML

    cat > /etc/httpd/conf.d/app.conf <<'APACHE'
    Listen 8080
    <VirtualHost *:8080>
        DocumentRoot /var/www/html
    </VirtualHost>
    APACHE

    systemctl enable httpd
    systemctl restart httpd
  EOF
  )

  tag_specifications {
    resource_type = "instance"

    tags = {
      Name = "${var.project_name}-app-server"
      Tier = "Application"
    }
  }

  tags = {
    Name = "${var.project_name}-launch-template"
  }
}