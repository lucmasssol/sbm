import logging
import azure.functions as func
from azure.storage.blob import BlobServiceClient

def main(myblob: func.InputStream):
    """
    Azure Function triggered by new CSV files in Blob Storage.
    Reads the file in streaming mode (chunk by chunk) to handle large files
    without exceeding memory limits.
    """
    logging.info(f"Processing blob: {myblob.name}, Size: {myblob.length} bytes")

    row_count = 0
    error_count = 0
    buffer = ""

    # Stream the blob content chunk by chunk (memory-efficient)
    while True:
        chunk = myblob.read(8192)  # Read 8KB at a time
        if not chunk:
            break

        buffer += chunk.decode('utf-8')
        lines = buffer.split('\n')

        # Process all complete lines, keep the last partial line in buffer
        for line in lines[:-1]:
            if row_count == 0:
                # First line is header - extract column names
                headers = [col.strip() for col in line.split(',')]
                logging.info(f"CSV headers: {headers}")
            else:
                result = process_row(line, headers)
                if not result:
                    error_count += 1
            row_count += 1

        buffer = lines[-1]

    # Process any remaining data in buffer
    if buffer.strip():
        process_row(buffer, headers)
        row_count += 1

    logging.info(f"Processing complete. Total rows: {row_count}, Errors: {error_count}")


def process_row(line: str, headers: list) -> bool:
    """Validate and transform a single CSV row."""
    try:
        values = [v.strip() for v in line.split(',')]

        if len(values) != len(headers):
            logging.warning(f"Row has {len(values)} columns, expected {len(headers)}")
            return False

        # Create a dict from headers + values
        record = dict(zip(headers, values))

        # Basic validation
        if not record.get('id'):
            logging.warning("Row missing required 'id' field")
            return False

        # Here you would write to Cosmos DB or another store
        # cosmos_client.upsert_item(record)

        return True

    except Exception as e:
        logging.error(f"Error processing row: {e}")
        return False
