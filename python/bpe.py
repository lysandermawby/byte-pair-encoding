#!/usr/bin/env python
"""implementation of byte pair encoding in python"""

# import bytearray
from pathlib import Path


class BPE:
    """
    implementation of the byte pair encoding algorithm
    """
    def __init__(self):
        pass


    def _load_data_to_str(self, data_path: Path) -> str:
        """loading data"""
        data = []
        with open(data_path, "r") as f:
            for line in f:
                data.append(line)
        data_str = "".join(data) 
        return data_str
    

    def _find_most_common_pair(self, ids: list[int]):
        """finding the most common pair of IDs"""
        pairs = [(x, y) for x, y in zip(ids[:-1], ids[1:])]
        counts = {}
        for pair in pairs:
            counts[pair] = counts.get(pair, 0) + 1
        highest_count = max(counts.items(), key = lambda x: x[1])[1]
        if highest_count == 1:
            return None
        most_common = max(counts.items(), key = lambda x: x[1])[0]
        return most_common
    

    def _replace_pair(self, ids: list[int], pair: tuple[int, int], placeholder_id: int):
        """replaces every instance of the given pair in the list of IDs with the provided placeholder ID"""
        new_ids = [] # don't do in place for indexing 
        index = 0
        while index < len(ids) - 1:
            if pair == (ids[index], ids[index+1]):
                new_ids.append(placeholder_id)
                index += 2 # skip both elements of the matched pair
            else:
                new_ids.append(ids[index])
                index += 1
        if index < len(ids): # append the final element if this was not consumed in a pair
            new_ids.append(ids[index])
        return new_ids


    def encode_text(self, text: str) -> tuple[dict[tuple[int, int], int], list[int]]:
        """
        encoding a provided text string
        handles the conversion into a byte array
        """    
        bytearr = bytearray(text, "utf-8")
        # get an array of bytes from the given text
        ids = list(bytearr)
        return self._encode(ids)

    def encode_file(self, file_path: Path) -> tuple[dict[tuple[int, int], int], list[int]]:
        """
        encoding a provided file path
        handles the reading of the file and the processing into a byte array
        """
        data_str = self._load_data_to_str(file_path)
        return self.encode_text(data_str)

    def _encode(self, ids: list[int]) -> tuple[dict[tuple[int, int], int], list[int]]:
        """
        main byte pair encoding implementation
        
        Outline:
        - Find the most common pair of bytes in the set
        - replace that pair with a new placeholder ID (which is currently unused by the set)
        - record this mapping in a lookup table
        - repeat until no further compression is possible (no pair occurs more than once)
        """
        
        # lookup table to be built up
        lookup_table = {}
        
        # maximum theoretical number of iterations is equal to the total number of elements (one substitution per iteration)
        starting_placeholder_id = max(ids) + 1 # starting placeholder value
        placeholder_id = starting_placeholder_id # gets incremented
        for i in range(len(ids)): # expect a break clause
            most_common_pair = self._find_most_common_pair(ids)
            if most_common_pair is None:
                break
            lookup_table[most_common_pair] = placeholder_id
            ids = self._replace_pair(ids, most_common_pair, placeholder_id)
            placeholder_id += 1

        return lookup_table, ids



    def encode_with_table(self, text: str, lookup_table: dict[tuple[int, int], int]) -> list[int]:
        """
        byte pair encoding implementatio using a known lookup table for tokenisation

        other approaches build this lookup table from scratch. this instead leverages a known table
        """
        ids = list(bytearray(text, "utf-8"))
        encoded_ids = ids
        while True:
            new_ids = []
            index = 0
            replacements = 0
            while index < len(encoded_ids) - 1:
                if (encoded_ids[index], encoded_ids[index+1]) in lookup_table.keys():
                    new_ids.append(lookup_table[(encoded_ids[index], encoded_ids[index+1])])
                    index += 2
                    replacements += 1
                else:
                    new_ids.append(encoded_ids[index])
                    index += 1
            encoded_ids = new_ids
            if replacements == 0:
                break
        return encoded_ids
    

    def decode(self, lookup_table: dict[tuple[int, int], int], encoded_ids: list[int]) -> list[int]:
        """
        decoding some ids based on a provided lookup table
        each pass, replace all IDs visible with their appropriate pairs
        note that this must be done in a loop due to the possibility that an ID might point to a pair that itself points to another pair
        """
        decoded_ids = list(encoded_ids)
        rev_lookup_table = {v: k for k, v in lookup_table.items()}
        while True: # expecting a break clause
            curr_decoded_ids = []
            replacements = 0
            for char in decoded_ids:
                if char in rev_lookup_table:
                    curr_decoded_ids.extend(rev_lookup_table[char])
                    replacements += 1
                else:
                    curr_decoded_ids.append(char)
            # check whether there are any replacements left to do
            decoded_ids = curr_decoded_ids
            if replacements == 0:
                break
        return decoded_ids
    

    def ids_to_text(self, ids: list[int]) -> str:
        """
        helper function to convert from ids to text
        """
        text = bytearray(ids).decode('utf-8')
        return text


def main():
    """the main script entry point"""
    bpe = BPE()
    file_path = Path(__file__).parent / "data" / "sample.txt"
    lookup_table, encoded_ids = bpe.encode_file(file_path)

    decoded_ids = bpe.decode(lookup_table, encoded_ids)
    decoded_text = bpe.ids_to_text(decoded_ids)

    assert decoded_text == bpe._load_data_to_str(file_path), "Decoded text is not identical to the input text"


if __name__ == '__main__':
    main()
