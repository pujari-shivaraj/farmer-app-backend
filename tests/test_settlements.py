import pytest
from fastapi import status
import models, schemas, crud


def test_get_approved_sample_by_farmer_exists(db_session):
    """Test getting approved sample when it exists."""
    # Create user and farmer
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
    
    # Create an approved sample
    approved_sample = models.Sample(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=100.0,
        status=models.SampleStatus.APPROVED,
        grade="A",
        approved_qty=95.0
    )
    db_session.add(approved_sample)
    db_session.commit()
    
    # Get approved sample
    result = crud.get_approved_sample_by_farmer(db_session, farmer.id)
    
    assert result is not None
    assert result.farmer_id == farmer.id
    assert result.status == models.SampleStatus.APPROVED
    assert result.approved_qty == 95.0


def test_get_approved_sample_by_farmer_not_exists(db_session):
    """Test getting approved sample when none exists."""
    # Create user and farmer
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
    
    # Get approved sample (should be None)
    result = crud.get_approved_sample_by_farmer(db_session, farmer.id)
    
    assert result is None


def test_get_approved_sample_ignores_pending(db_session):
    """Test that only approved samples are returned, not pending ones."""
    # Create user and farmer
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
    
    # Create a pending sample
    pending_sample = models.Sample(
        farmer_id=farmer.id,
        crop_type="Cotton",
        sample_qty=100.0,
        status=models.SampleStatus.PENDING
    )
    db_session.add(pending_sample)
    db_session.commit()
    
    # Get approved sample (should be None since we only have pending)
    result = crud.get_approved_sample_by_farmer(db_session, farmer.id)
    
    assert result is None
