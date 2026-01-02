#!/bin/bash

# Create a bastion VM for AlloyDB access

PROJECT_ID="bright-voltage-473106-k0"
ZONE="asia-south1-a"
VM_NAME="lyntx-bastion"

echo "Creating bastion VM for database access..."

# Create the VM
gcloud compute instances create ${VM_NAME} \
    --zone=${ZONE} \
    --machine-type=e2-micro \
    --network=lyntx-vpc \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=10GB \
    --project=${PROJECT_ID} \
    --metadata=startup-script='#!/bin/bash
apt-get update
apt-get install -y postgresql-client-14
echo "Bastion VM ready for AlloyDB access!"'

echo ""
echo "✅ Bastion VM created!"
echo ""
echo "To connect to your database:"
echo "1. SSH into the bastion VM:"
echo "   gcloud compute ssh ${VM_NAME} --zone=${ZONE} --project=${PROJECT_ID}"
echo ""
echo "2. Once in the VM, connect to AlloyDB:"
echo "   psql 'postgresql://postgres:LyntX2026Prod!@10.29.0.2:5432/postgres'"
echo ""
echo "This VM costs about $5/month and provides direct database access."