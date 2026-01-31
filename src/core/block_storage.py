"""
Block storage management.
"""
from src.exceptions import InvalidOperationError


class Block:
    """Represents a single storage block."""
    
    def __init__(self, block_id: int, size: int):
        self.block_id = block_id
        self.data = bytearray(size)
        self.is_free = True
    
    def write(self, data: bytes):
        """Write data to block."""
        if len(data) > len(self.data):
            raise InvalidOperationError(f"Data exceeds block size")
        
        # Clear block first
        self.data = bytearray(len(self.data))
        
        # Write new data
        for i, byte in enumerate(data):
            self.data[i] = byte
    
    def read(self) -> bytes:
        """Read data from block."""
        return bytes(self.data)
    
    def clear(self):
        """Clear block data."""
        self.data = bytearray(len(self.data))
    
    def allocate(self):
        """Mark block as allocated."""
        self.is_free = False
    
    def deallocate(self):
        """Mark block as free."""
        self.is_free = True
        self.clear()
    
    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            'block_id': self.block_id,
            'data': bytes(self.data),
            'is_free': self.is_free
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Block':
        """Deserialize from dictionary."""
        block = Block(data['block_id'], len(data['data']))
        block.data = bytearray(data['data'])
        block.is_free = data['is_free']
        return block


class BlockStorage:
    """Manages all storage blocks."""
    
    def __init__(self, num_blocks: int, block_size: int):
        self.num_blocks = num_blocks
        self.block_size = block_size
        self.blocks = [Block(i, block_size) for i in range(num_blocks)]
    
    def get_block(self, block_id: int) -> Block:
        """Get block by ID."""
        if block_id < 0 or block_id >= self.num_blocks:
            raise InvalidOperationError(f"Invalid block ID: {block_id}")
        return self.blocks[block_id]
    
    def allocate_block(self, block_id: int):
        """Allocate a block."""
        block = self.get_block(block_id)
        block.allocate()
    
    def deallocate_block(self, block_id: int):
        """Deallocate a block."""
        block = self.get_block(block_id)
        block.deallocate()
    
    def get_free_blocks(self):
        """Get list of free block IDs."""
        return [b.block_id for b in self.blocks if b.is_free]
    
    def get_free_block_count(self) -> int:
        """Get number of free blocks."""
        return sum(1 for b in self.blocks if b.is_free)
    
    def get_storage_stats(self):
        """Get storage statistics."""
        total = self.num_blocks
        free = self.get_free_block_count()
        used = total - free
        
        return {
            'total_blocks': total,
            'used_blocks': used,
            'free_blocks': free,
            'block_size': self.block_size,
            'total_storage': total * self.block_size,
            'used_storage': used * self.block_size,
            'free_storage': free * self.block_size
        }
    
    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            'num_blocks': self.num_blocks,
            'block_size': self.block_size,
            'blocks': [block.to_dict() for block in self.blocks]
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'BlockStorage':
        """Deserialize from dictionary."""
        storage = BlockStorage(data['num_blocks'], data['block_size'])
        storage.blocks = [Block.from_dict(b) for b in data['blocks']]
        return storage
