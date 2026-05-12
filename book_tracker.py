#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Book Tracker - Консольное приложение для управления списком прочитанных книг
Автор: Иван Иванов
"""

import json
import os
from collections import deque
from abc import ABC, abstractmethod


# ==================== МОДЕЛЬ (Model) ====================

class Book:
    """Класс книги с инкапсуляцией"""

    def __init__(self, title, author, genre, pages):
        self._title = title
        self._author = author
        self._genre = genre
        self._pages = pages

    # Геттеры
    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def genre(self):
        return self._genre

    @property
    def pages(self):
        return self._pages

    # Сеттеры с валидацией
    @title.setter
    def title(self, value):
        if not value or not value.strip():
            raise ValueError("Название книги не может быть пустым!")
        self._title = value.strip()

    @author.setter
    def author(self, value):
        if not value or not value.strip():
            raise ValueError("Имя автора не может быть пустым!")
        self._author = value.strip()

    @genre.setter
    def genre(self, value):
        if not value or not value.strip():
            raise ValueError("Жанр не может быть пустым!")
        self._genre = value.strip()

    @pages.setter
    def pages(self, value):
        try:
            pages_int = int(value)
            if pages_int <= 0:
                raise ValueError("Количество страниц должно быть положительным числом!")
            self._pages = pages_int
        except ValueError:
            raise ValueError("Количество страниц должно быть целым числом!")

    def to_dict(self):
        """Преобразование в словарь для JSON"""
        return {
            'title': self._title,
            'author': self._author,
            'genre': self._genre,
            'pages': self._pages
        }

    @classmethod
    def from_dict(cls, data):
        """Создание книги из словаря"""
        return cls(data['title'], data['author'], data['genre'], data['pages'])

    def __str__(self):
        return f"{self._title} | {self._author} | {self._genre} | {self._pages} стр."


class Action:
    """Класс для хранения истории действий (стек)"""

    def __init__(self, action_type, description, book_title=None):
        self.action_type = action_type  # 'add', 'edit', 'delete'
        self.description = description
        self.book_title = book_title
        self.timestamp = None

        from datetime import datetime
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def __str__(self):
        return f"[{self.timestamp}] {self.description}"


class BookModel:
    """Модель для работы с данными книг"""

    def __init__(self):
        self.books = []
        self.history = deque(maxlen=50)  # Очередь для истории действий (макс 50)
        self.data_file = "books.json"
        self.load_data()

    def add_book(self, title, author, genre, pages):
        """Добавление книги"""
        book = Book(title, author, genre, pages)
        self.books.append(book)

        # Добавление в историю
        action = Action('add', f"Добавлена книга: {title}", title)
        self.history.append(action)

        self.save_data()
        return book

    def get_all_books(self):
        """Получение всех книг"""
        return self.books.copy()

    def get_book_by_index(self, index):
        """Получение книги по индексу"""
        if 0 <= index < len(self.books):
            return self.books[index]
        return None

    def update_book(self, index, title=None, author=None, genre=None, pages=None):
        """Редактирование книги"""
        if not (0 <= index < len(self.books)):
            raise IndexError("Книга не найдена!")

        book = self.books[index]
        old_title = book.title

        if title is not None:
            book.title = title
        if author is not None:
            book.author = author
        if genre is not None:
            book.genre = genre
        if pages is not None:
            book.pages = pages

        # Добавление в историю
        action = Action('edit', f"Отредактирована книга: {old_title}", book.title)
        self.history.append(action)

        self.save_data()
        return book

    def delete_book(self, index):
        """Удаление книги"""
        if not (0 <= index < len(self.books)):
            raise IndexError("Книга не найдена!")

        deleted_book = self.books.pop(index)

        # Добавление в историю
        action = Action('delete', f"Удалена книга: {deleted_book.title}", deleted_book.title)
        self.history.append(action)

        self.save_data()
        return deleted_book

    def filter_by_genre(self, genre):
        """Фильтрация по жанру"""
        if not genre:
            return self.books
        return [book for book in self.books if book.genre.lower() == genre.lower()]

    def filter_by_pages(self, min_pages=None, max_pages=None):
        """Фильтрация по количеству страниц"""
        result = self.books

        if min_pages is not None:
            result = [book for book in result if book.pages >= min_pages]
        if max_pages is not None:
            result = [book for book in result if book.pages <= max_pages]

        return result

    def get_history(self):
        """Получение истории действий"""
        return list(self.history)

    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            data = {
                'books': [book.to_dict() for book in self.books],
                'history': [{'action_type': a.action_type,
                           'description': a.description,
                           'book_title': a.book_title,
                           'timestamp': a.timestamp} for a in self.history]
            }
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False

    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.books = [Book.from_dict(book) for book in data.get('books', [])]

                # Загрузка истории
                self.history.clear()
                for action_data in data.get('history', []):
                    action = Action(action_data['action_type'],
                                  action_data['description'],
                                  action_data.get('book_title'))
                    action.timestamp = action_data['timestamp']
                    self.history.append(action)

                return True
            except Exception as e:
                print(f"⚠️ Ошибка загрузки: {e}")
                return False
        return False


# ==================== ПРЕДСТАВЛЕНИЕ (View) ====================

class BookView:
    """Класс представления для вывода данных"""

    @staticmethod
    def show_menu():
        """Отображение главного меню"""
        print("\n" + "="*60)
        print("         📚 BOOK TRACKER - Трекер книг 📚")
        print("="*60)
        print("1. 📖 Добавить книгу")
        print("2. 📋 Список всех книг")
        print("3. ✏️ Редактировать книгу")
        print("4. 🗑️ Удалить книгу")
        print("5. 🔍 Фильтрация книг")
        print("6. 📜 История действий")
        print("7. 💾 Сохранить данные")
        print("8. 📂 Загрузить данные")
        print("0. 🚪 Выход")
        print("="*60)

    @staticmethod
    def show_books(books, title="Список книг"):
        """Отображение списка книг в таблице"""
        if not books:
            print("\n📭 Нет книг для отображения.")
            return

        print(f"\n{'='*80}")
        print(f"📚 {title}")
        print(f"{'='*80}")
        print(f"{'№':<4} {'Название':<25} {'Автор':<20} {'Жанр':<15} {'Страниц':<8}")
        print(f"{'-'*80}")

        for i, book in enumerate(books):
            print(f"{i+1:<4} {book.title:<25} {book.author:<20} {book.genre:<15} {book.pages:<8}")

        print(f"{'='*80}")
        print(f"📊 Всего книг: {len(books)}")

    @staticmethod
    def show_history(history):
        """Отображение истории действий"""
        if not history:
            print("\n📭 История действий пуста.")
            return

        print("\n" + "="*70)
        print("📜 ИСТОРИЯ ДЕЙСТВИЙ")
        print("="*70)

        for i, action in enumerate(reversed(history), 1):
            print(f"{i}. {action}")

        print("="*70)

    @staticmethod
    def get_book_input():
        """Получение данных книги от пользователя"""
        print("\n--- Введите данные книги ---")

        title = input("📖 Название: ").strip()
        while not title:
            print("❌ Название не может быть пустым!")
            title = input("📖 Название: ").strip()

        author = input("✍️ Автор: ").strip()
        while not author:
            print("❌ Имя автора не может быть пустым!")
            author = input("✍️ Автор: ").strip()

        genre = input("🎭 Жанр: ").strip()
        while not genre:
            print("❌ Жанр не может быть пустым!")
            genre = input("🎭 Жанр: ").strip()

        while True:
            try:
                pages = input("📄 Количество страниц: ").strip()
                pages_int = int(pages)
                if pages_int <= 0:
                    print("❌ Количество страниц должно быть положительным!")
                    continue
                break
            except ValueError:
                print("❌ Введите целое число!")

        return title, author, genre, pages_int

    @staticmethod
    def get_edit_input(book):
        """Получение данных для редактирования"""
        print(f"\n--- Редактирование книги: {book.title} ---")
        print("Оставьте поле пустым, чтобы не менять значение")

        title = input(f"📖 Название [{book.title}]: ").strip()
        author = input(f"✍️ Автор [{book.author}]: ").strip()
        genre = input(f"🎭 Жанр [{book.genre}]: ").strip()

        pages = None
        pages_input = input(f"📄 Страницы [{book.pages}]: ").strip()
        if pages_input:
            try:
                pages = int(pages_input)
                if pages <= 0:
                    print("❌ Количество страниц должно быть положительным!")
                    pages = None
            except ValueError:
                print("❌ Введите целое число!")

        return title if title else None, author if author else None, genre if genre else None, pages

    @staticmethod
    def show_message(message, is_error=False):
        """Отображение сообщения"""
        if is_error:
            print(f"\n❌ {message}")
        else:
            print(f"\n✅ {message}")

    @staticmethod
    def get_filter_choice():
        """Получение выбора фильтрации"""
        print("\n--- Фильтрация книг ---")
        print("1. По жанру")
        print("2. По количеству страниц")
        print("3. Сбросить фильтр")
        print("0. Назад")

        choice = input("Выберите действие: ").strip()
        return choice

    @staticmethod
    def get_genre_filter():
        """Получение жанра для фильтрации"""
        genre = input("🎭 Введите жанр: ").strip()
        return genre

    @staticmethod
    def get_pages_filter():
        """Получение диапазона страниц для фильтрации"""
        print("\n--- Фильтр по страницам ---")
        min_pages = input("Минимум страниц (Enter для пропуска): ").strip()
        max_pages = input("Максимум страниц (Enter для пропуска): ").strip()

        min_pages = int(min_pages) if min_pages else None
        max_pages = int(max_pages) if max_pages else None

        return min_pages, max_pages

    @staticmethod
    def get_book_index(books, action="выберите"):
        """Получение индекса книги"""
        if not books:
            return None

        BookView.show_books(books)

        try:
            index = int(input(f"\n🔢 Введите номер книги для {action}: ")) - 1
            if 0 <= index < len(books):
                return index
            else:
                print("❌ Неверный номер!")
                return None
        except ValueError:
            print("❌ Введите число!")
            return None


# ==================== КОНТРОЛЛЕР (Controller) ====================

class BookController:
    """Контроллер для обработки команд пользователя"""

    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.current_filter = None
        self.filter_type = None

    def run(self):
        """Запуск приложения"""
        self.view.show_message("Добро пожаловать в Book Tracker!")

        while True:
            self.view.show_menu()
            choice = input("Выберите действие: ").strip()

            if choice == '0':
                self.view.show_message("До свидания! Спасибо за использование Book Tracker!")
                break

            elif choice == '1':
                self.add_book()

            elif choice == '2':
                self.show_all_books()

            elif choice == '3':
                self.edit_book()

            elif choice == '4':
                self.delete_book()

            elif choice == '5':
                self.filter_books()

            elif choice == '6':
                self.show_history()

            elif choice == '7':
                self.save_data()

            elif choice == '8':
                self.load_data()

            else:
                self.view.show_message("Неверный выбор! Попробуйте снова.", is_error=True)

    def add_book(self):
        """Добавление книги"""
        try:
            title, author, genre, pages = self.view.get_book_input()
            book = self.model.add_book(title, author, genre, pages)
            self.view.show_message(f"Книга '{book.title}' успешно добавлена!")
        except ValueError as e:
            self.view.show_message(str(e), is_error=True)

    def show_all_books(self):
        """Показать все книги"""
        books = self.model.get_all_books()
        if self.current_filter:
            books = self.apply_current_filter(books)
            self.view.show_books(books, f"Отфильтрованные книги ({self.filter_type})")
        else:
            self.view.show_books(books, "Все книги")

    def edit_book(self):
        """Редактирование книги"""
        books = self.model.get_all_books()
        index = self.view.get_book_index(books, "редактирования")

        if index is not None:
            book = books[index]
            try:
                title, author, genre, pages = self.view.get_edit_input(book)
                updated_book = self.model.update_book(index, title, author, genre, pages)
                self.view.show_message(f"Книга '{updated_book.title}' успешно обновлена!")
            except ValueError as e:
                self.view.show_message(str(e), is_error=True)

    def delete_book(self):
        """Удаление книги"""
        books = self.model.get_all_books()
        index = self.view.get_book_index(books, "удаления")

        if index is not None:
            confirm = input(f"🗑️ Вы уверены, что хотите удалить книгу '{books[index].title}'? (y/n): ").lower()
            if confirm == 'y':
                deleted_book = self.model.delete_book(index)
                self.view.show_message(f"Книга '{deleted_book.title}' удалена!")
            else:
                self.view.show_message("Операция отменена")

    def filter_books(self):
        """Фильтрация книг"""
        choice = self.view.get_filter_choice()

        if choice == '1':
            genre = self.view.get_genre_filter()
            if genre:
                self.current_filter = {'type': 'genre', 'value': genre}
                self.filter_type = f"Жанр: {genre}"
                filtered = self.model.filter_by_genre(genre)
                self.view.show_books(filtered, f"Книги жанра '{genre}'")
            else:
                self.view.show_message("Жанр не может быть пустым!", is_error=True)

        elif choice == '2':
            min_pages, max_pages = self.view.get_pages_filter()
            if min_pages is not None or max_pages is not None:
                self.current_filter = {'type': 'pages', 'min': min_pages, 'max': max_pages}
                filter_str = []
                if min_pages:
                    filter_str.append(f">={min_pages}")
                if max_pages:
                    filter_str.append(f"<={max_pages}")
                self.filter_type = f"Страницы: {' и '.join(filter_str)}"
                filtered = self.model.filter_by_pages(min_pages, max_pages)
                self.view.show_books(filtered, f"Книги с количеством страниц {' и '.join(filter_str)}")
            else:
                self.view.show_message("Введите хотя бы один параметр фильтра!", is_error=True)

        elif choice == '3':
            self.reset_filter()

        elif choice == '0':
            return

        else:
            self.view.show_message("Неверный выбор!", is_error=True)

    def apply_current_filter(self, books):
        """Применение текущего фильтра к списку книг"""
        if not self.current_filter:
            return books

        if self.current_filter['type'] == 'genre':
            return [b for b in books if b.genre.lower() == self.current_filter['value'].lower()]
        elif self.current_filter['type'] == 'pages':
            return self.model.filter_by_pages(
                self.current_filter.get('min'),
                self.current_filter.get('max')
            )
        return books

    def reset_filter(self):
        """Сброс фильтра"""
        self.current_filter = None
        self.filter_type = None
        self.view.show_message("Фильтр сброшен!")
        self.show_all_books()

    def show_history(self):
        """Показать историю действий"""
        history = self.model.get_history()
        self.view.show_history(history)

    def save_data(self):
        """Сохранение данных"""
        if self.model.save_data():
            self.view.show_message("Данные сохранены!")

    def load_data(self):
        """Загрузка данных"""
        if self.model.load_data():
            self.view.show_message("Данные загружены!")
            self.reset_filter()
        else:
            self.view.show_message("Не удалось загрузить данные!", is_error=True)


# ==================== ГЛАВНАЯ ФУНКЦИЯ ====================

def main():
    """Главная функция запуска приложения"""
    try:
        model = BookModel()
        view = BookView()
        controller = BookController(model, view)
        controller.run()
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана. До свидания!")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")


if __name__ == "__main__":
    main()
