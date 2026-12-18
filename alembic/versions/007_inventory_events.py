"""Add inventory_events: append-only history of item stock changes

items only holds current state, so every quantity change overwrote the
last one. This table records each create, adjustment, reassign and delete
so usage over time can be analysed. No foreign keys, so history survives
item deletion and label renumbering.

Revision ID: 007_inventory_events
Revises: 006_drop_storage_classes
Create Date: 2026-12-17 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '007_inventory_events'
down_revision = '006_drop_storage_classes'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'inventory_events',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('kind', sa.String(length=20), nullable=False),
        sa.Column('item_id', sa.BigInteger(), nullable=False),
        sa.Column('previous_item_id', sa.BigInteger(), nullable=True),
        sa.Column('item_name', sa.String(length=200), nullable=False),
        sa.Column('category_id', sa.Integer(), nullable=False),
        sa.Column('quantity_before', sa.Float(), nullable=True),
        sa.Column('quantity_after', sa.Float(), nullable=True),
        sa.Column('delta', sa.Float(), nullable=True),
        sa.Column('par_level', sa.Float(), nullable=False),
        sa.Column(
            'occurred_at',
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'ix_inventory_events_item_id_occurred_at',
        'inventory_events',
        ['item_id', 'occurred_at'],
    )
    op.create_index(
        'ix_inventory_events_occurred_at', 'inventory_events', ['occurred_at']
    )


def downgrade() -> None:
    op.drop_index('ix_inventory_events_occurred_at', table_name='inventory_events')
    op.drop_index(
        'ix_inventory_events_item_id_occurred_at', table_name='inventory_events'
    )
    op.drop_table('inventory_events')
