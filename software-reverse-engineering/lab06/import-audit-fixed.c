#include <stdio.h>
#include <stdlib.h>

#define MAX_RECORD_BYTES 32u

static int import_file(const char *path)
{
    unsigned char record[MAX_RECORD_BYTES];
    FILE *input = fopen(path, "rb");

    if (input == NULL) {
        perror("open");
        return 1;
    }

    if (fseek(input, 0, SEEK_END) != 0) {
        fclose(input);
        return 1;
    }

    long length = ftell(input);
    rewind(input);

    if (length <= 0) {
        fprintf(stderr, "error: input file is empty or truncated\n");
        fclose(input);
        return 1;
    }

    if ((unsigned long) length > sizeof(record)) {
        fprintf(stderr, "error: input exceeds maximum record size (%zu bytes)\n", sizeof(record));
        fclose(input);
        return 1;
    }

    size_t imported = fread(record, 1, (size_t) length, input);
    if (ferror(input)) {
        fprintf(stderr, "error: failed while reading input\n");
        fclose(input);
        return 1;
    }

    if (fclose(input) != 0) {
        perror("close");
        return 1;
    }

    printf("imported %zu bytes; record begins with 0x%02x\n", imported, record[0]);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        fprintf(stderr, "usage: %s INPUT_FILE\n", argv[0]);
        return 2;
    }

    return import_file(argv[1]);
}
