# SPDX-License-Identifier: MPL-2.0
"""Produktidentität von Glide für „Über diese App“ und „Weitere Projekte“ (G6.4).

Tk-frei und netzfrei. Der gemeinsame Softwarekatalog nennt für jedes Produkt
einen belegten Katalogstand. Für die laufende Anwendung gilt jedoch deren
tatsächliche App-Version aus der kanonischen Versionsquelle; sie wird hier als
abgeleitete Ansicht über den Katalog gelegt, ohne den Katalog selbst oder die
gemeinsame Katalogdatei zu verändern und ohne die Version ein zweites Mal zu
pflegen. Die Katalogeinträge anderer Produkte bleiben unverändert.
"""

import dataclasses

from glide_shell import software_catalog


def running_catalog(catalog, product_id, version):
    """Katalogansicht, in der das laufende Produkt seine tatsächliche Version trägt.

    Fehlt das Produkt oder die Version, bleibt der Katalog unverändert. Andere
    Produkte, Probleme, Quelle, Katalogversion und Logo-Basisordner bleiben
    erhalten, damit Logos und Meldungen wie bisher aufgelöst werden.
    """
    if catalog is None or not version:
        return catalog
    product = catalog.get(product_id)
    if product is None or product.version == version:
        return catalog
    products = [dataclasses.replace(item, version=str(version)) if item.id == product_id else item
                for item in catalog.products()]
    return software_catalog.Catalog(products, catalog.problems, source=catalog.source,
                                    catalog_version=catalog.catalog_version, base_dir=catalog.base_dir)


def about_info(product_id, name, version, *, status="prerelease", data_format=None, data_folder=None, labels=None):
    """Laufzeitangaben des Hosts für die Technikzeilen der „Über“-Seite."""
    labels = labels or {}
    extra = {}
    if data_format not in (None, ""):
        extra[labels.get("data_format", "Data format")] = str(data_format)
    if data_folder not in (None, ""):
        extra[labels.get("data_folder", "Data folder")] = str(data_folder)
    return software_catalog.AppInfo(product_id=product_id, name=name, version=str(version), status=status, extra=extra)


def about_options(t, license_id):
    """Hostangaben der Seite „Über diese App“ (Beschreibung, Urheber, Links, Lizenz); `t` ist der Übersetzer."""
    return dict(
        tagline=t("brand.description", "Gedanken ordnen. Arbeit bewegen."),
        description_title=t("about.story.title", "Warum mir Glide wichtig ist"),
        description=t(
            "about.story.text",
            "Gedanken sollten festgehalten werden können, bevor sie im Alltag untergehen. "
            "Aufgaben und Projekte sollen ihren Platz finden, ohne selbst zur nächsten Aufgabe zu werden.",
        ),
        credits=(
            ("♥ " + t("about.credit.code", "Mit Herz programmiert"), t("about.credit.code_detail", "KI-verstärkt")),
            ("♥ " + t("about.credit.design", "Mit Herz gestaltet"), t("about.credit.design_detail", "Ohne KI")),
        ),
        extra_links=(
            ("GitHub", "https://github.com/n05a-design"),
            (t("about.link.website", "Webseite"), "https://shaye.de"),
            ("Instagram", "https://www.instagram.com/off.shaye/"),
        ),
        license_text=license_id,
        hero_logo_size=96,
    )


def ecosystem_options(t):
    """Hostangaben der Seite „Weitere Projekte“: Beschriftungen aus dem Übersetzungskatalog."""
    return dict(texts={
        "status": {
            "concept": t("ui.more_programs.status.concept", "Konzept"),
            "development": t("ui.more_programs.status.development", "In Entwicklung"),
            "prerelease": t("ui.more_programs.status.prerelease", "Vorabversion"),
            "released": t("ui.more_programs.status.released", "Veröffentlicht"),
            "maintenance": t("ui.more_programs.status.maintenance", "Wartung"),
            "discontinued": t("ui.more_programs.status.discontinued", "Eingestellt"),
        },
        "links": {
            "website": t("ui.more_programs.link.website", "Website"),
            "repository": t("ui.more_programs.link.repository", "Quellcode"),
            "documentation": t("ui.more_programs.link.documentation", "Dokumentation"),
            "download": t("ui.more_programs.link.download", "Downloads"),
        },
        "license": t("ui.more_programs.license", "Lizenz"),
        "version": t("ui.more_programs.version", "Version"),
        "this_app": t("ui.more_programs.this_app", "Diese Anwendung"),
    })

