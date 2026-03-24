"""
Image Storage Service - NiceGUI Mock Application
Version: 2.0 (Auto Parts)
Mock application based on functional requirements with auto parts data.
"""

import uuid
import random
from datetime import datetime
from nicegui import app, ui
from typing import Optional
from datetime import timedelta


# ============== Mock Data - Auto Parts ==============

class MockProduct:
    """Mock product data for auto parts"""
    def __init__(self, id: str, article: str, name: str, guid: str, 
                 image_count: int = 0, status: str = "pending", 
                 last_modified: Optional[datetime] = None, deleted: bool = False):
        self.id = id
        self.article = article
        self.name = name
        self.guid = guid
        self.image_count = image_count
        self.status = status  # "uploaded", "pending", "error"
        self.last_modified = last_modified or datetime.now()
        self.deleted = deleted
        self.images: list[dict] = []  # List of image metadata


class MockSyncLog:
    """Mock sync log entry"""
    def __init__(self, id: str, operation_type: str, start_time: datetime, 
                 end_time: Optional[datetime], status: str, count: int = 0, details: str = ""):
        self.id = id
        self.operation_type = operation_type
        self.start_time = start_time
        self.end_time = end_time
        self.status = status
        self.count = count
        self.details = details


# Auto parts mock data - generate 100k+ products
def generate_mock_products():
    """Generate 100,000+ mock products"""
    products = []
    
    categories = [
        ("Фильтр масляный", "A11"),
        ("Фильтр воздушный", "A12"),
        ("Фильтр салонный", "A13"),
        ("Колодки тормозные передние", "A21"),
        ("Колодки тормозные задние", "A22"),
        ("Свеча зажигания", "A31"),
        ("Ремень ГРМ", "A41"),
        ("Ремень приводной", "A42"),
        ("Амортизатор передний", "A51"),
        ("Амортизатор задний", "A52"),
        ("Диск сцепления", "A61"),
        ("Корзина сцепления", "A62"),
        ("Шаровая опора", "A71"),
        ("Наконечник рулевой", "A72"),
        ("Радиатор охлаждения", "A81"),
        ("Вентилятор радиатора", "A82"),
        ("Сайлентблок передний", "A91"),
        ("Сайлентблок задний", "A92"),
        ("Подшипник ступичный", "B01"),
        ("Подшипник выжимной", "B02"),
    ]
    
    brands = ["VOLF", "NGK", "Bosch", "Gates", "ContiTech", "Kayaba", "Sachs", "TRW", "SKF", "Lemforder"]
    statuses = ["uploaded", "pending", "error"]
    
    for i in range(1, 100001):
        cat_name, cat_code = categories[i % len(categories)]
        brand = brands[i % len(brands)]
        article = f"{cat_code}-{i:07d}"
        name = f"{cat_name} {brand}"
        guid = f"{article.lower()}-{i:04d}-4f97-b7ec-f4b9a4cd5e7e"
        
        # 30% have 0 images, rest have random 1-5
        if i % 10 < 3:
            image_count = 0
            status = statuses[i % 3] if i % 10 > 0 else "error"
        else:
            image_count = (i % 5) + 1
            status = statuses[i % 3]
        
        products.append(MockProduct(
            str(i), article, name, guid, 
            image_count, status,
            datetime.now() - timedelta(days=i % 30)
        ))
    
    return products

MOCK_PRODUCTS = generate_mock_products()

# Sync logs mock data
base_time = datetime.now()
SYNC_LOGS = [
    MockSyncLog("1", "Загрузка базы", base_time - timedelta(hours=2), base_time - timedelta(hours=1, minutes=30), "success", 20, "Загружено 20 товаров"),
    MockSyncLog("2", "Выгрузка ссылок", base_time - timedelta(hours=4), base_time - timedelta(hours=3, minutes=45), "success", 15, "Выгружено 15 ссылок"),
    MockSyncLog("3", "Загрузка изменений", base_time - timedelta(hours=6), base_time - timedelta(hours=5, minutes=30), "error", 5, "Ошибка подключения к 1С"),
    MockSyncLog("4", "Выгрузка ссылок", base_time - timedelta(hours=8), base_time - timedelta(hours=7, minutes=20), "success", 10, "Выгружено 10 ссылок"),
    MockSyncLog("5", "Загрузка базы", base_time - timedelta(hours=12), base_time - timedelta(hours=10, minutes=45), "success", 20, "Загружено 20 товаров"),
]


# ============== Helper Functions ==============

def get_status_icon(status: str):
    """Return icon and color for product status"""
    if status == "uploaded":
        return "✅", "green"
    elif status == "pending":
        return "⏳", "orange"
    elif status == "error":
        return "❌", "red"
    return "❓", "grey"


# ============== Login Page ==============

@ui.page('/login')
def login_page():
    ui.page_title("Вход - Image Storage Service")
    
    if app.storage.user.get("username"):
        ui.navigate.to("/")
        return
    
    with ui.card().classes('w-full max-w-xs mx-auto mt-15'):
        ui.label("Сервис хранения изображений").classes('text-h5 text-bold text-center mb-4')
        ui.label("Автозапчасти").classes('text-subtitle1 text-grey-7 text-center mb-6')
        
        username_input = ui.input('Имя пользователя', placeholder='Введите имя пользователя')
        password_input = ui.input('Пароль', placeholder='Введите пароль', password=True, password_toggle_button=True)
        
        error_label = ui.label("").classes('text-red text-body2')
        
        def try_login():
            if username_input.value == "admin" and password_input.value == "admin123":
                app.storage.user["username"] = username_input.value
                ui.navigate.to("/")
            else:
                error_label.text = "Неверное имя пользователя или пароль"
        
        ui.button("Войти", on_click=try_login).props('color=primary size=lg').classes('w-full')


# ============== Main Page - Product List ==============

@ui.page('/')
def main_page():
    ui.page_title("Список товаров - Image Storage Service")
    
    # Check authentication
    if not app.storage.user.get("username"):
        ui.navigate.to("/login")
        return
    
    # Header with navigation
    with ui.header().classes('bg-light-blue-2'):
        with ui.row().classes('w-full items-center justify-between'):
            ui.label("Сервис хранения изображений").classes('text-h6')
            ui.button("Журнал", on_click=lambda: ui.navigate.to('/logs')).props('flat size=sm').classes('ml-4')
            with ui.row().classes('items-center ml-auto'):
                ui.label(f"Пользователь: {app.storage.user.get('username', '')}").classes('text-body2 mr-4')
                ui.button("Выйти", on_click=lambda: (app.storage.user.clear(), ui.navigate.to('/login'))).props('flat size=sm')
    
    # Filter panel
    with ui.card().classes('w-full mb-4 p-4'):
        with ui.row().classes('w-full items-center gap-4'):
            search_input = ui.input('Поиск', placeholder='Поиск по артикулу, наименованию или GUID').props(' outlined')
            status_filter = ui.select(label='Статус загрузки', options=['Все', 'Ожидает выгрузки', 'Выгружено', 'Ошибка'], value='Все').props('outlined')
            images_filter = ui.select(label='Наличие изображений', options=['Все', 'Есть изображения', 'Нет изображений'], value='Все').props('outlined')
            ui.button('Сбросить фильтры', on_click=lambda: (search_input.set_value(''), status_filter.set_value('Все'), images_filter.set_value('Все'))).props('flat')
    
    # Global operations buttons
    with ui.row().classes('w-full mb-4 gap-2'):
        ui.button('🔄 Заново загрузить полную базу', on_click=lambda: ui.notify('Запущена полная синхронизация...', type='warning')).props('color=primary')
        ui.button('📥 Загрузить изменения', on_click=lambda: ui.notify('Загружаются изменения...', type='warning')).props('color=primary')
        ui.button('📤 Выгрузить всё', on_click=lambda: ui.notify('Начата выгрузка ссылок...', type='info')).props('color=secondary')
    
    # Pagination state stored in app.storage for persistence
    if not hasattr(app.storage.user, 'current_page'):
        app.storage.user['current_page'] = 1
    if not hasattr(app.storage.user, 'page_size'):
        app.storage.user['page_size'] = 50
    
    # Product table with pagination
    table = None
    
    def get_filtered_products_list():
        """Get filtered products list with pagination"""
        filtered = MOCK_PRODUCTS
        search = search_input.value.lower() if search_input.value else ""
        
        if search:
            filtered = [p for p in filtered if search in p.article.lower() or search in p.name.lower() or search in p.guid.lower()]
        
        if status_filter.value == 'Ожидает выгрузки':
            filtered = [p for p in filtered if p.status == "pending"]
        elif status_filter.value == 'Выгружено':
            filtered = [p for p in filtered if p.status == "uploaded"]
        elif status_filter.value == 'Ошибка':
            filtered = [p for p in filtered if p.status == "error"]
        
        if images_filter.value == 'Есть изображения':
            filtered = [p for p in filtered if p.image_count > 0]
        elif images_filter.value == 'Нет изображений':
            filtered = [p for p in filtered if p.image_count == 0]
        
        return filtered
    
    def update_table():
        nonlocal table
        current_p = app.storage.user.get('current_page', 1)
        p_size = app.storage.user.get('page_size', 50)
        
        filtered = get_filtered_products_list()
        total_count = len(filtered)
        
        # Reset to page 1 if current page is out of bounds
        max_page = (total_count + p_size - 1) // p_size
        if max_page > 0 and current_p > max_page:
            current_p = 1
            app.storage.user['current_page'] = 1
        if max_page == 0:
            current_p = 1
            app.storage.user['current_page'] = 1
        
        # Get page data
        start = (current_p - 1) * p_size
        end = start + p_size
        page_data = filtered[start:end]
        
        # Build table rows
        rows = []
        for p in page_data:
            icon, _ = get_status_icon(p.status)
            rows.append({
                "thumbnail": "🖼️" if p.image_count > 0 else "📷",
                "article": p.article,
                "name": p.name,
                "guid": p.guid[:8] + "...",
                "images": p.image_count,
                "status": icon
            })
        
        if table:
            table.rows = rows
            table.pagination = {'rowsPerPage': p_size, 'page': current_p, 'total': total_count}
        else:
            with ui.card().classes('w-full'):
                ui.label(f"Всего товаров: {total_count}").classes('text-body2 text-grey-7 mb-2')
                table = ui.table(
                    columns=[
                        {'name': 'thumbnail', 'label': '', 'field': 'thumbnail', 'align': 'center', 'style': 'width: 50px'},
                        {'name': 'article', 'label': 'Артикул', 'field': 'article', 'align': 'left', 'sortable': True},
                        {'name': 'name', 'label': 'Наименование', 'field': 'name', 'align': 'left'},
                        {'name': 'guid', 'label': 'GUID', 'field': 'guid', 'align': 'left'},
                        {'name': 'images', 'label': 'Фото', 'field': 'images', 'align': 'center', 'sortable': True},
                        {'name': 'status', 'label': 'Статус', 'field': 'status', 'align': 'center'},
                    ],
                    rows=rows,
                    row_key='article',
                    pagination={'rowsPerPage': p_size, 'page': current_p, 'total': total_count},
                ).classes('w-full')
    
    # Bind filter events
    search_input.on_value_change(lambda e: (app.storage.user.__setitem__('current_page', 1), update_table()))
    status_filter.on_value_change(lambda e: (app.storage.user.__setitem__('current_page', 1), update_table()))
    images_filter.on_value_change(lambda e: (app.storage.user.__setitem__('current_page', 1), update_table()))
    
    # Pagination controls
    with ui.row().classes('w-full justify-between items-center mt-2'):
        with ui.row().classes('items-center gap-2'):
            ui.label('Записей на странице:')
            ui.select(options=[10, 20, 50, 100], value=50, on_change=lambda e: (
                app.storage.user.__setitem__('page_size', e.value),
                app.storage.user.__setitem__('current_page', 1),
                update_table()
            )).props('dense outlined').classes('w-20')
        
        # Page navigation
        def go_to_page(page):
            app.storage.user['current_page'] = page
            update_table()
        
        ui.button("«", on_click=lambda: go_to_page(1)).props('flat dense')
        ui.button("‹", on_click=lambda: go_to_page(max(1, app.storage.user.get('current_page', 1) - 1))).props('flat dense')
        ui.label("Страница").classes('mx-2')
        ui.button("›", on_click=lambda: go_to_page(app.storage.user.get('current_page', 1) + 1)).props('flat dense')
        ui.button("»", on_click=lambda: go_to_page(2000)).props('flat dense')  # 100k/50 = 2000 pages
    
    # Initial render
    update_table()


# ============== Product Detail Page ==============

@ui.page('/product/{article}')
def product_page(article: str):
    ui.page_title(f"Товар {article} - Image Storage Service")
    
    # Check authentication
    if not app.storage.user.get("username"):
        ui.navigate.to("/login")
        return
    
    # Find product
    product = next((p for p in MOCK_PRODUCTS if p.article == article), None)
    
    if not product:
        ui.label("Товар не найден").classes('text-h6 text-center pa-10')
        ui.button("Назад к списку", on_click=lambda: ui.navigate.to('/')).props('flat color=primary')
        return
    
    # Header
    with ui.header().classes('bg-light-blue-2'):
        with ui.row().classes('w-full items-center'):
            ui.button("← Назад к списку", on_click=lambda: ui.navigate.to('/')).props('flat')
            ui.label(f"{product.article} - {product.name}").classes('text-h6 ml-4')
    
    # Main content
    with ui.row().classes('w-full gap-4'):
        # Left column - Upload and gallery
        with ui.column().classes('w-2/3'):
            with ui.card().classes('w-full mb-4'):
                ui.label("Загрузка изображений").classes('text-subtitle1 text-bold mb-2')
                
                if product.deleted:
                    ui.label("Товар удален. Загрузка изображений недоступна.").classes('text-red mb-4')
                else:
                    # Upload zone
                    ui.upload(
                        multiple=True,
                        max_file_size=10_000_000,
                        on_upload=lambda e: ui.notify(f"Загружено файлов: {len(e.files)}", type='positive')
                    ).props('outlined dropzone').classes('w-full')
                    
                    with ui.row().classes('w-full items-center'):
                        ui.label("📁 Перетащите файлы сюда или нажмите для выбора").classes('text-center text-grey-7')
                        ui.label("Максимальный размер: 10 МБ").classes('text-caption text-grey-6 text-center')
            
            # Gallery
            with ui.card().classes('w-full'):
                ui.label("Галерея изображений").classes('text-subtitle1 text-bold mb-2')
                
                if product.image_count == 0:
                    ui.label("Изображения не загружены").classes('text-grey-6 mb-4')
                else:
                    # Grid of thumbnails
                    with ui.grid(columns=4).classes('w-full gap-2'):
                        for i in range(product.image_count):
                            with ui.card().classes('relative'):
                                ui.html(f'<div style="width: 100%; aspect-ratio: 1; background: #e0e0e0; display: flex; align-items: center; justify-content: center;">🖼️</div>')
                                ui.label(f"{i+1}").classes('absolute-top-right bg-white pa-1 text-caption')
                                with ui.row().classes('absolute-bottom justify-center gap-1'):
                                    ui.button(icon="delete", on_click=lambda: ui.notify("Изображение удалено", type='warning')).props('flat round size=sm color=negative')
                                    ui.button(icon="zoom_in", on_click=lambda: ui.notify("Открыть полноэкранный режим", type='info')).props('flat round size=sm')
                    
                    ui.label("💡 Перетащите миниатюры для изменения порядка").classes('text-caption text-grey-6 mt-2')
        
        # Right column - Product info
        with ui.column().classes('w-1/3'):
            with ui.card().classes('w-full mb-4'):
                ui.label("Информация о товаре из 1С").classes('text-subtitle1 text-bold mb-2')
                ui.label(f"GUID: {product.guid}").classes('text-body2')
                ui.label(f"Дата изменения: {product.last_modified.strftime('%d.%m.%Y %H:%M')}").classes('text-body2 text-grey-7')
                ui.label(f"Артикул: {product.article}").classes('text-body2')
                ui.label(f"Наименование: {product.name}").classes('text-body2')
            
            # Status
            with ui.card().classes('w-full mb-4'):
                ui.label("Статус синхронизации").classes('text-subtitle1 text-bold mb-2')
                icon, color = get_status_icon(product.status)
                status_text = "Выгружено" if product.status == "uploaded" else "Ожидает выгрузки" if product.status == "pending" else "Ошибка"
                ui.html(f'<span style="font-size: 24px; color: {color}">{icon}</span> <span style="color: {color}">{status_text}</span>').classes('text-body2')
            
            # Actions
            with ui.card().classes('w-full'):
                ui.button("💾 Сохранить порядок", on_click=lambda: (ui.notify("Порядок сохранен", type='positive'), product.__setattr__('status', 'pending'))).props('color=primary')
                ui.button("📤 Выгрузить в 1С сейчас", on_click=lambda: ui.notify("Начата выгрузка...", type='info')).props('color=secondary')


# ============== Logs Page ==============

@ui.page('/logs')
def logs_page():
    ui.page_title("Журнал синхронизации - Image Storage Service")
    
    # Check authentication
    if not app.storage.user.get("username"):
        ui.navigate.to("/login")
        return
    
    # Header
    with ui.header().classes('bg-light-blue-2'):
        with ui.row().classes('w-full items-center'):
            ui.button("← Назад", on_click=lambda: ui.navigate.to('/')).props('flat')
            ui.label("Журнал синхронизации").classes('text-h6 ml-4')
    
    # Logs table
    with ui.card().classes('w-full'):
        ui.label("Журнал операций").classes('text-subtitle1 text-bold mb-4')
        
        rows = []
        for log in SYNC_LOGS:
            status_text = "✅ Успешно" if log.status == "success" else "❌ Ошибка"
            rows.append({
                "start_time": log.start_time.strftime('%d.%m.%Y %H:%M:%S'),
                "end_time": log.end_time.strftime('%d.%m.%Y %H:%M:%S') if log.end_time else "-",
                "operation": log.operation_type,
                "status": status_text,
                "count": str(log.count)
            })
        
        ui.table(
            columns=[
                {'name': 'start_time', 'label': 'Время начала', 'field': 'start_time', 'align': 'left'},
                {'name': 'end_time', 'label': 'Время окончания', 'field': 'end_time', 'align': 'left'},
                {'name': 'operation', 'label': 'Тип операции', 'field': 'operation', 'align': 'left'},
                {'name': 'status', 'label': 'Статус', 'field': 'status', 'align': 'center'},
                {'name': 'count', 'label': 'Товаров', 'field': 'count', 'align': 'center'},
            ],
            rows=rows,
            row_key='start_time'
        ).props('flat bordered')
        
        def show_all_logs():
            with ui.dialog() as dialog, ui.card().classes('w-full max-w-2xl'):
                ui.label("Детали журнала").classes('text-h6 mb-4')
                for log in SYNC_LOGS:
                    with ui.card().classes('w-full mb-2 p-2'):
                        ui.label(f"{log.start_time.strftime('%d.%m.%Y %H:%M:%S')} - {log.operation_type}").classes('text-body2 text-bold')
                        ui.label(f"Статус: {'Успешно' if log.status == 'success' else 'Ошибка'} | Товаров: {log.count}").classes('text-body2')
                        ui.label(f"Детали: {log.details}").classes('text-caption')
                ui.button("Закрыть", on_click=dialog.close).props('flat')
            dialog.open()
        
        ui.button("Показать все детали", on_click=show_all_logs).props('flat color=primary').classes('mt-4')


# ============== App Entry Point ==============

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        title='Image Storage Service',
        port=12000,
        reload=False,
        show=False,
        storage_secret='image-storage-secret-v2'
    )