from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.admin.pictures import delete_unused, picture_file, save_alts
from app.admin.schemas import CertificateContent, CertificateData, Picture
from app.db import DbSession
from app.models import Certificate

router = APIRouter()


def find_certificate(certificate_id: int, session: DbSession) -> Certificate:
    certificate = session.get(Certificate, certificate_id)
    if certificate is None:
        raise HTTPException(status_code=404, detail="There is no such certificate")
    return certificate


FoundCertificate = Annotated[Certificate, Depends(find_certificate)]


def certificate_data(certificate: Certificate) -> CertificateData:
    image = certificate.image
    return CertificateData(
        id=certificate.id,
        content=CertificateContent(
            title=certificate.title,
            issuer=certificate.issuer,
            issued_on=certificate.issued_on,
            url=certificate.url,
            image=Picture(id=image.id, alt=image.alt) if image else None,
        ),
        picture=picture_file(image) if image else None,
    )


def save(certificate: Certificate, content: CertificateContent, session: Session) -> None:
    save_alts([content.image] if content.image else [], session)
    for column, value in content.model_dump(exclude={"image"}).items():
        setattr(certificate, column, value)
    certificate.image_id = content.image.id if content.image else None
    session.add(certificate)
    session.commit()


@router.get("/certificates")
def list_certificates(session: DbSession) -> list[CertificateData]:
    certificates = session.scalars(
        select(Certificate).order_by(Certificate.position, Certificate.id)
    )
    return [certificate_data(certificate) for certificate in certificates]


@router.post("/certificates", status_code=201)
def create_certificate(content: CertificateContent, session: DbSession) -> CertificateData:
    last = session.scalar(select(func.max(Certificate.position))) or 0
    certificate = Certificate(position=last + 1)
    save(certificate, content, session)
    return certificate_data(certificate)


@router.put("/certificates/order", status_code=204)
def order_certificates(ids: list[int], session: DbSession) -> None:
    for position, certificate_id in enumerate(ids):
        session.execute(
            update(Certificate).where(Certificate.id == certificate_id).values(position=position)
        )
    session.commit()


@router.put("/certificates/{certificate_id}")
def change_certificate(
    certificate: FoundCertificate, content: CertificateContent, session: DbSession
) -> CertificateData:
    save(certificate, content, session)
    return certificate_data(certificate)


@router.delete("/certificates/{certificate_id}", status_code=204)
def delete_certificate(certificate: FoundCertificate, session: DbSession) -> None:
    session.delete(certificate)
    session.commit()
    delete_unused(session)
