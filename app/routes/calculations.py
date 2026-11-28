from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import get_current_active_user
from app.models.calculation import Calculation
from app.schemas.calculation import (
    CalculationCreate,
    CalculationRead,
    CalculationUpdate
)
from app.schemas.user import UserResponse
from app.operations.calculationfactory import calculate

router = APIRouter(
    prefix="/calculations",
    tags=["Calculations"]
)


@router.get("/", response_model=list[CalculationRead])
def get_calculations(
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_active_user)
):
    return db.query(Calculation).filter(
        Calculation.user_id == current_user.id
    ).all()


@router.get("/{calculation_id}", response_model=CalculationRead)
def get_calculation(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_active_user)
):
    calculation = db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == current_user.id
    ).first()

    if calculation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        )

    return calculation


@router.post(
    "/",
    response_model=CalculationRead,
    status_code=status.HTTP_201_CREATED
)
def create_calculation(
    calculation_data: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_active_user)
):
    result = calculate(
        calculation_data.a,
        calculation_data.b,
        calculation_data.type
    )

    calculation = Calculation(
        a=calculation_data.a,
        b=calculation_data.b,
        type=calculation_data.type,
        result=result,
        user_id=current_user.id
    )

    db.add(calculation)
    db.commit()
    db.refresh(calculation)

    return calculation


@router.put("/{calculation_id}", response_model=CalculationRead)
def update_calculation(
    calculation_id: int,
    calculation_data: CalculationUpdate,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_active_user)
):
    calculation = db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == current_user.id
    ).first()

    if calculation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        )

    update_data = calculation_data.model_dump(exclude_unset=True)

    new_a = update_data.get("a", calculation.a)
    new_b = update_data.get("b", calculation.b)
    new_type = update_data.get("type", calculation.type)

    if new_type == "divide" and new_b == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot divide by zero"
        )

    calculation.a = new_a
    calculation.b = new_b
    calculation.type = new_type
    calculation.result = calculate(new_a, new_b, new_type)

    db.commit()
    db.refresh(calculation)

    return calculation


@router.delete(
    "/{calculation_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_calculation(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_active_user)
):
    calculation = db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == current_user.id
    ).first()

    if calculation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        )

    db.delete(calculation)
    db.commit()

    return None