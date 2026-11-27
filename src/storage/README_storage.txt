B2 Bit Fabric Storage

SQLite-backed local storage for B1/B2 and ordinary uploaded files.

Commands:
  python b2_storage.py upload FILE
  python b2_storage.py make-b2 FILE OUTPUT.b2
  python b2_storage.py inspect FILE.b2
  python b2_storage.py import-b2 FILE.b2
  python b2_storage.py list
  python b2_storage.py export OBJECT_ID OUTPUT

The SQLite database is created automatically. Uploaded content is stored as data and is never executed.
