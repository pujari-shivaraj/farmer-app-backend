import pytest
from fastapi import status
import models, schemas, crud


def test_create_sample_success(db_session, client):
    """Test that a sample can be created successfully for a farmer with no existing samples."""
    # Create a user and farmer first
    user = models.User(username="testuser", password_hash="hashedpass", role="user")
    db_session.add(user)
    db_session.commit()
    
    farmer = models.Farmer(
        name="Test Farmer",
        village="Test Village",
        aadhaar="123456789012",
        mobile="9876543210",
        sowing_acre=5.0,
        seed_packets=10,
        user_id=user.id
    )
    db_session.add(farmer)
    db_session.commit()
    
    # Create a sample
    sample_data = schemas.SampleCreate(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=100.0
    )
    
    result = crud.create_sample(db_session, sample_data)
    
    assert result is not None
    assert result.farmer_id == farmer.id
    assert result.crop_type == "Cotton"
    assert result.sample_qty == 100.0
    assert result.status == models.SampleStatus.PENDING


def test_create_sample_with_pending_sample(db_session):
    """Test that a sample can be created when farmer has a pending sample."""
    # Create a user and farmer
    user = models.User(username="testuser2", password_hash="hashedpass", role="user")
    db_session.add(user)
    db_session.commit()
    
    farmer = models.Farmer(
        name="Test Farmer 2",
        village="Test Village",
        aadhaar="123456789013",
        mobile="9876543211",
        sowing_acre=5.0,
        seed_packets=10,
        user_id=user.id
    )
    db_session.add(farmer)
    db_session.commit()
    
    # Create a pending sample
    pending_sample = models.Sample(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=50.0,
        status=models.SampleStatus.PENDING
    )
    db_session.add(pending_sample)
    db_session.commit()
    
    # Try to create another sample
    sample_data = schemas.SampleCreate(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=100.0
    )
    
    result = crud.create_sample(db_session, sample_data)
    
    # Should succeed because existing sample is only pending
    assert result is not None
    assert result.farmer_id == farmer.id


def test_create_sample_with_rejected_sample(db_session):
    """Test that a sample can be created when farmer has a rejected sample."""
    # Create a user and farmer
    user = models.User(username="testuser3", password_hash="hashedpass", role="user")
    db_session.add(user)
    db_session.commit()
    
    farmer = models.Farmer(
        name="Test Farmer 3",
        village="Test Village",
        aadhaar="123456789014",
        mobile="9876543212",
        sowing_acre=5.0,
        seed_packets=10,
        user_id=user.id
    )
    db_session.add(farmer)
    db_session.commit()
    
    # Create a rejected sample
    rejected_sample = models.Sample(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=50.0,
        status=models.SampleStatus.REJECTED
    )
    db_session.add(rejected_sample)
    db_session.commit()
    
    # Try to create another sample
    sample_data = schemas.SampleCreate(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=100.0
    )
    
    result = crud.create_sample(db_session, sample_data)
    
    # Should succeed because existing sample is rejected
    assert result is not None
    assert result.farmer_id == farmer.id


def test_create_sample_with_approved_sample_fails(db_session):
    """Test that a sample CANNOT be created when farmer already has an approved sample."""
    # Create a user and farmer
    user = models.User(username="testuser4", password_hash="hashedpass", role="user")
    db_session.add(user)
    db_session.commit()
    
    farmer = models.Farmer(
        name="Test Farmer 4",
        village="Test Village",
        aadhaar="123456789015",
        mobile="9876543213",
        sowing_acre=5.0,
        seed_packets=10,
        user_id=user.id
    )
    db_session.add(farmer)
    db_session.commit()
    
    # Create an approved sample
    approved_sample = models.Sample(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=50.0,
        status=models.SampleStatus.APPROVED,
        grade="A",
        approved_qty=50.0
    )
    db_session.add(approved_sample)
    db_session.commit()
    
    # Try to create another sample
    sample_data = schemas.SampleCreate(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=100.0
    )
    
    result = crud.create_sample(db_session, sample_data)
    
    # Should fail and return None
    assert result is None

