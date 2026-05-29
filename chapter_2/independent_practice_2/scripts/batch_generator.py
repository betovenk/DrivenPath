# Principios de Data Engineering
# Batch Generator

# 1.- Recolectar los datos
# La cual se genera con Python nuestra propia data


# Antes de comenzar descargaremos librerías e importarlas
import random
import csv
import logging
import uuid
from datetime import datetime, date, timedelta
from pathlib import Path

import polars as pl
from faker import Faker


# Configuración de logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[logging.StreamHandler()]
)


# Función para crear los datos
def create_data(locale: str) -> Faker:
    logging.info(f'Created synthetic data for locale: {locale.split("_")[-1]} country code.')
    return Faker(locale)


# Función para generar un registro de datos
def generate_record(fake: Faker) -> list:

    # Aquí se generan los datos random
    person_name = fake.name()
    user_name = person_name.replace(" ", "").lower()
    email = f"{user_name}@{fake.free_email_domain()}"
    personal_number = fake.ssn()
    birth_date = fake.date_of_birth()
    address = fake.address().replace("\n", ", ")
    phone_number = fake.phone_number()
    mac_address = fake.mac_address()
    ip_address = fake.ipv4()
    clabe = fake.iban()
    accessed_at = fake.date_time_between(start_date='-1y')

    session_duration = random.randint(0, 36_000)  # Duración de la sesión en segundos
    download_speed = round(random.uniform(0.1, 1_000), 2)  # Velocidad de descarga en Mbps
    upload_speed = round(random.uniform(0.1, 800), 2)  # Velocidad de subida en Mbps
    consumed_traffic = random.randint(0, 2_000_000)  # Tráfico consumido

    # Se retorna una lista con los datos generados
    return [
        person_name,
        user_name,
        email,
        personal_number,
        birth_date,
        address,
        phone_number,
        mac_address,
        ip_address,
        clabe,
        accessed_at,
        session_duration,
        download_speed,
        upload_speed,
        consumed_traffic
    ]


# Generación de datos y guardado en un archivo CSV
def write_to_csv(file_path: str, rows: int) -> None:
    fake = create_data('es_MX')

    # Definir los nombres de las columnas
    header = [
        'person_name',
        'user_name',
        'email',
        'personal_number',
        'birth_date',
        'address',
        'phone_number',
        'mac_address',
        'ip_address',
        'clabe',
        'accessed_at',
        'session_duration',
        'download_speed',
        'upload_speed',
        'consumed_traffic'
    ]

    # Escribir los datos en un archivo CSV
    with open(file_path, mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)

        for _ in range(rows):
            writer.writerow(generate_record(fake))

    # Mensaje de logging para indicar que se ha completado la generación de datos
    logging.info(f'Written {rows} records to the CSV file.')


# Función para agregar una columna con IDs únicos
def add_id(file_name: str) -> None:

    # Cargar CSV en Polars
    df = pl.read_csv(file_name)

    # Lista de los UUIDs generados
    uuid_list = [str(uuid.uuid4()) for _ in range(df.height)]

    # Agregar la columna de UUID al dataframe
    df = df.with_columns(
        pl.Series("unique_id", uuid_list)
    )

    # Guardar el dataframe actualizado en el mismo archivo CSV
    df.write_csv(file_name)

    logging.info('Added unique_id column to the CSV file.')


# Función para actualizar el archivo CSV con los nuevos datos generados
def update_csv(file_name: str, run: str) -> None:

    # Actualizar columna del tiempo solo si es una corrida posterior
    if run == "next":
        current_time = datetime.now().replace(microsecond=0)
        yesterday_time = str(current_time - timedelta(days=1))

        df = pl.read_csv(file_name)

        df = df.with_columns(
            pl.lit(yesterday_time).alias("accessed_at")
        )

        df.write_csv(file_name)

        # Mensaje de logging para indicar que se ha actualizado el archivo CSV
        logging.info('Updated accessed_at timestamp.')


# Parte de extracción
if __name__ == "__main__":

    # Logging starting of the process.
    logging.info(f"Started batch processing for {date.today()}.")

    # Crear carpeta de salida si no existe
    Path("data_2").mkdir(parents=True, exist_ok=True)

    # Define the output file name with today's date.
    # output_file = f"/work_2/data_2/batch_{date.today()}.csv"
    output_file = f"data_2/batch_{date.today()}.csv"

    # Define number of records: first run - 100_372; next runs random number.
    if str(date.today()) == "2026-05-19":
        records = 100_372
        run_type = "first"
    else:
        records = random.randint(0, 1_101)
        run_type = "next"

    # Generate and write records to the CSV.
    write_to_csv(output_file, records)

    # Add UUID to dataset.
    add_id(output_file)

    # Update the timestamp.
    update_csv(output_file, run_type)

    # Logging ending of the process.
    logging.info(f"Finished batch processing for {date.today()}.")